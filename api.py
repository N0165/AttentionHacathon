"""
api.py
──────
AttentionX FastAPI backend.
Provides REST endpoints for video processing (alternative to Streamlit).

Usage:
    uvicorn api:app --reload --host 0.0.0.0 --port 8000
"""

import os
import uuid
import asyncio
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import config
from processors.audio_analyzer  import extract_audio, analyze_audio
from processors.transcriber     import transcribe_video
from processors.ai_analyzer     import analyze_with_gemini
from processors.video_processor import process_clip
from utils.helpers              import get_video_info, sanitize_filename

# ─────────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AttentionX API",
    description="Automated Content Repurposing Engine — AttentionX AI Hackathon",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job store (use Redis/DB in production)
JOBS: dict = {}


# ─────────────────────────────────────────────────────────────────────────────
# Pydantic models
# ─────────────────────────────────────────────────────────────────────────────

class JobStatus(BaseModel):
    job_id:   str
    status:   str          # queued | processing | done | error
    step:     str = ""
    progress: float = 0.0
    clips:    list  = []
    error:    str   = ""


class ClipInfo(BaseModel):
    index:    int
    start:    float
    end:      float
    duration: float
    hook:     str
    title:    str
    insight:  str
    file:     str


# ─────────────────────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    return {"message": "AttentionX API is running ⚡", "version": "1.0.0"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}


@app.post("/process", tags=["Processing"])
async def process_video(
    background_tasks: BackgroundTasks,
    file:         UploadFile = File(...),
    gemini_key:   str        = Form(...),
    n_clips:      int        = Form(3),
    whisper_model: str       = Form("base"),
):
    """
    Upload a video and start the processing pipeline.
    Returns a job_id for polling status.
    """
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {
        "status":   "queued",
        "step":     "Queued",
        "progress": 0.0,
        "clips":    [],
        "error":    "",
    }

    # Save uploaded file
    suffix = Path(file.filename).suffix or ".mp4"
    tmp_dir = tempfile.mkdtemp(dir=config.TEMP_DIR)
    video_path = os.path.join(tmp_dir, f"input{suffix}")

    with open(video_path, "wb") as f:
        f.write(await file.read())

    background_tasks.add_task(
        _run_pipeline,
        job_id=job_id,
        video_path=video_path,
        gemini_key=gemini_key,
        n_clips=n_clips,
        whisper_model=whisper_model,
    )

    return {"job_id": job_id, "message": "Processing started"}


@app.get("/status/{job_id}", tags=["Processing"], response_model=JobStatus)
async def get_status(job_id: str):
    """Poll the status of a processing job."""
    if job_id not in JOBS:
        raise HTTPException(404, f"Job {job_id} not found")
    j = JOBS[job_id]
    return JobStatus(
        job_id=job_id,
        status=j["status"],
        step=j.get("step", ""),
        progress=j.get("progress", 0.0),
        clips=j.get("clips", []),
        error=j.get("error", ""),
    )


@app.get("/download/{job_id}/{clip_index}", tags=["Download"])
async def download_clip(job_id: str, clip_index: int):
    """Download a generated clip by job_id and clip index."""
    if job_id not in JOBS:
        raise HTTPException(404, "Job not found")

    job = JOBS[job_id]
    if job["status"] != "done":
        raise HTTPException(400, "Job is not complete yet")

    clips = job.get("clips", [])
    if clip_index >= len(clips):
        raise HTTPException(404, "Clip index out of range")

    file_path = clips[clip_index].get("file", "")
    if not os.path.exists(file_path):
        raise HTTPException(404, "Clip file not found on disk")

    return FileResponse(
        file_path,
        media_type="video/mp4",
        filename=os.path.basename(file_path),
    )


@app.get("/jobs", tags=["Processing"])
async def list_jobs():
    """List all jobs and their statuses."""
    return [
        {"job_id": k, "status": v["status"], "n_clips": len(v.get("clips", []))}
        for k, v in JOBS.items()
    ]


# ─────────────────────────────────────────────────────────────────────────────
# Background pipeline
# ─────────────────────────────────────────────────────────────────────────────

def _update(job_id: str, step: str, progress: float):
    JOBS[job_id]["step"]     = step
    JOBS[job_id]["progress"] = progress
    JOBS[job_id]["status"]   = "processing"
    print(f"[{job_id[:8]}] {step} ({progress*100:.0f}%)")


def _run_pipeline(
    job_id:       str,
    video_path:   str,
    gemini_key:   str,
    n_clips:      int,
    whisper_model: str,
):
    try:
        JOBS[job_id]["status"] = "processing"

        # 1. Video info
        _update(job_id, "Reading video info…", 0.02)
        info     = get_video_info(video_path)
        duration = info.get("duration_seconds", 0)

        # 2. Extract audio
        _update(job_id, "Extracting audio…", 0.05)
        audio_path = video_path + "_audio.wav"
        extract_audio(video_path, audio_path)

        # 3. Audio peaks
        _update(job_id, "Analyzing audio energy peaks…", 0.12)
        peaks = analyze_audio(audio_path, n_peaks=20)

        # 4. Transcription
        _update(job_id, f"Transcribing with Whisper ({whisper_model})…", 0.15)
        transcript_data = transcribe_video(audio_path, model_size=whisper_model)

        # 5. Gemini
        _update(job_id, "Analyzing with Gemini AI…", 0.50)
        clips_meta = analyze_with_gemini(
            transcript=transcript_data["text"],
            segments=transcript_data["segments"],
            api_key=gemini_key,
            n_clips=n_clips,
            total_duration=duration,
            audio_peaks=peaks,
        )

        # 6. Render clips
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        output_clips = []

        for i, clip in enumerate(clips_meta):
            safe_name = sanitize_filename(clip.get("title", f"clip_{i+1}"))
            out_path  = os.path.join(
                config.OUTPUT_DIR, f"{job_id[:8]}_{i+1}_{safe_name}.mp4"
            )
            base_pct = 0.55 + i / len(clips_meta) * 0.40

            def cb(frac, bp=base_pct, tot=len(clips_meta)):
                _update(job_id, f"Rendering clip {i+1}/{tot}…",
                        bp + frac * (0.40 / tot))

            process_clip(
                video_path=video_path,
                output_path=out_path,
                start=clip["start"],
                end=clip["end"],
                hook=clip.get("hook", ""),
                words=transcript_data["words"],
                progress_callback=cb,
            )

            output_clips.append({
                "index":    i,
                "start":    clip["start"],
                "end":      clip["end"],
                "duration": round(clip["end"] - clip["start"], 1),
                "hook":     clip.get("hook", ""),
                "title":    clip.get("title", ""),
                "insight":  clip.get("insight", ""),
                "file":     out_path,
            })

        JOBS[job_id].update({
            "status":   "done",
            "step":     "Complete!",
            "progress": 1.0,
            "clips":    output_clips,
        })

        # Cleanup
        if os.path.exists(audio_path):
            os.remove(audio_path)

    except Exception as e:
        JOBS[job_id].update({
            "status": "error",
            "error":  str(e),
            "step":   "Error",
        })
        raise
