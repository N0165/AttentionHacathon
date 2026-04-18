# ⚡ AttentionX — Automated Content Repurposing Engine

> *Turn a 60-minute lecture into 5 viral short clips — automatically.*

**Built for the UnsaidTalks AttentionX AI Hackathon**

---

## 🎯 What It Does

AttentionX takes long-form educational videos (lectures, podcasts, workshops) and automatically:

1. **🎙 Transcribes** the full audio using OpenAI Whisper (with word-level timestamps)
2. **📊 Detects Emotional Peaks** using Librosa audio energy + spectral contrast analysis
3. **🤖 Identifies Best Moments** using Google Gemini 1.5 Flash (LLM analysis of transcript)
4. **📱 Smart-Crops to Vertical** (16:9 → 9:16) with MediaPipe face tracking
5. **✍️ Renders Karaoke Captions** with word-level timing + viral hook headlines

One mentorship session → a week's worth of TikTok/Reels-ready content.

---

## 🎬 Demo Video

> 📹 **[Watch Demo on Google Drive](YOUR_DEMO_VIDEO_LINK_HERE)**
>
> *(Replace this link before submission)*

---

## ✨ Features

| Feature | Technology | Description |
|---|---|---|
| Speech-to-text | OpenAI Whisper | Word-level timestamps for karaoke captions |
| Emotional peak detection | Librosa + SciPy | RMS energy + spectral contrast analysis |
| AI clip selection | Google Gemini 1.5 Flash | Transcript analysis with 1M token context |
| Face tracking | MediaPipe | Smooth face-following vertical crop |
| Video processing | OpenCV + MoviePy | Frame-level processing + audio merge |
| Hook generation | Gemini AI | Viral 8-word headlines per clip |
| Web UI | Streamlit | Beautiful drag-and-drop interface |
| REST API | FastAPI | Programmatic access for integrations |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AttentionX Pipeline                       │
│                                                             │
│  [Video Upload]                                             │
│       │                                                     │
│       ▼                                                     │
│  ┌─────────────┐    ┌──────────────┐    ┌───────────────┐  │
│  │   Whisper   │    │   Librosa    │    │    Gemini     │  │
│  │ Transcribe  │ +  │ Audio Peaks  │ →  │  AI Analysis  │  │
│  │(word-level) │    │ (energy/RMS) │    │(clip selection│  │
│  └─────────────┘    └──────────────┘    │  + hooks)     │  │
│                                         └───────────────┘  │
│                              │                              │
│                              ▼                              │
│                   ┌────────────────────┐                   │
│                   │   Video Processor  │                   │
│                   │  ┌──────────────┐  │                   │
│                   │  │  MediaPipe   │  │                   │
│                   │  │ Face Track   │  │                   │
│                   │  └──────────────┘  │                   │
│                   │  ┌──────────────┐  │                   │
│                   │  │ Smart Crop   │  │                   │
│                   │  │  16:9→9:16   │  │                   │
│                   │  └──────────────┘  │                   │
│                   │  ┌──────────────┐  │                   │
│                   │  │   Captions   │  │                   │
│                   │  │  + Hook UI   │  │                   │
│                   │  └──────────────┘  │                   │
│                   └────────────────────┘                   │
│                              │                              │
│                              ▼                              │
│                   [Viral Short-Form Clips]                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- FFmpeg installed (`brew install ffmpeg` / `apt install ffmpeg`)
- A Google Gemini API key ([get one free](https://aistudio.google.com/))

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/attentionx.git
cd attentionx

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### Run the Streamlit App

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

### Run the FastAPI Backend (Optional)

```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

API docs at `http://localhost:8000/docs`

---

## 📁 Project Structure

```
attentionx/
├── app.py                    # 🎨 Streamlit web application
├── api.py                    # 🔌 FastAPI REST backend
├── config.py                 # ⚙️  Configuration constants
├── requirements.txt          # 📦 Python dependencies
├── .env.example              # 🔑 Environment variable template
│
├── processors/
│   ├── __init__.py
│   ├── audio_analyzer.py     # 📊 Librosa peak detection
│   ├── transcriber.py        # 🎙 OpenAI Whisper transcription
│   ├── ai_analyzer.py        # 🤖 Google Gemini AI analysis
│   └── video_processor.py   # 🎬 OpenCV + MediaPipe + MoviePy
│
├── utils/
│   ├── __init__.py
│   └── helpers.py            # 🛠 Shared utility functions
│
├── output/                   # 📤 Generated clips saved here
├── temp/                     # 🗂 Temporary processing files
│
└── .streamlit/
    └── config.toml           # 🎨 Streamlit theme config
```

---

## 🔌 API Reference

### POST `/process`
Upload a video and start the processing pipeline.

```bash
curl -X POST http://localhost:8000/process \
  -F "file=@lecture.mp4" \
  -F "gemini_key=YOUR_API_KEY" \
  -F "n_clips=5" \
  -F "whisper_model=base"
```

Response:
```json
{ "job_id": "abc-123", "message": "Processing started" }
```

### GET `/status/{job_id}`
Poll processing status.

```bash
curl http://localhost:8000/status/abc-123
```

Response:
```json
{
  "job_id": "abc-123",
  "status": "done",
  "progress": 1.0,
  "clips": [
    {
      "index": 0,
      "start": 145.2,
      "end": 208.7,
      "hook": "This One Mindset Shift Changes Everything",
      "file": "output/abc-123_1_mindset_shift.mp4"
    }
  ]
}
```

### GET `/download/{job_id}/{clip_index}`
Download a generated clip.

```bash
curl -O http://localhost:8000/download/abc-123/0
```

---

## ⚙️ Configuration

Edit `.env` to configure:

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | — | **Required.** Your Gemini API key |
| `WHISPER_MODEL` | `base` | `tiny/base/small/medium/large` |
| `MAX_CLIPS` | `5` | Max clips to generate per video |
| `CLIP_MIN_DURATION` | `30` | Min clip length (seconds) |
| `CLIP_MAX_DURATION` | `90` | Max clip length (seconds) |
| `OUTPUT_DIR` | `output` | Directory for generated clips |

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| **AI / LLM** | Google Gemini 1.5 Flash |
| **Speech-to-Text** | OpenAI Whisper |
| **Audio Analysis** | Librosa, SciPy |
| **Face Detection** | MediaPipe |
| **Video Processing** | OpenCV, MoviePy |
| **Caption Rendering** | Pillow (PIL) |
| **Web Frontend** | Streamlit |
| **REST API** | FastAPI, Uvicorn |
| **Language** | Python 3.10+ |

---

## 🎓 How the AI Works

### Step 1 — Audio Energy Peaks (Librosa)
- Loads audio at original sample rate
- Computes **RMS energy** (how loud is the speaker?)
- Computes **spectral contrast** (how emotionally varied is the speech?)
- Combines both signals (60% RMS + 40% contrast)
- Finds local peaks with `scipy.signal.find_peaks` (min 30s between peaks)

### Step 2 — AI Transcript Analysis (Gemini 1.5 Flash)
- Sends the **full timestamped transcript** to Gemini
- Audio peak timestamps provided as additional context
- Gemini returns structured JSON: `{start, end, hook, title, insight}` per clip
- Falls back to audio-only selection if Gemini fails

### Step 3 — Smart Vertical Crop (MediaPipe)
- Samples face positions at 2fps (efficient)
- Smooths X-position trajectory with a Gaussian filter (no jitter)
- Interpolates to full frame-rate for smooth panning
- Falls back to center crop if no face detected

### Step 4 — Karaoke Captions (Whisper word timestamps)
- Whisper returns word-level `start/end` timestamps
- Sliding 6-word window centered on current word
- Currently spoken word highlighted in orange
- Semi-transparent black background strip for readability
- Hook headline rendered at top with bright yellow Syne font

---

## 📊 Evaluation Criteria Alignment

| Criterion | Weight | How We Address It |
|---|---|---|
| **User Experience** | 25% | Beautiful Streamlit UI, drag-and-drop upload, real-time progress, download cards |
| **Impact** | 20% | Solves the real problem: 60min → 5 ready-to-post clips automatically |
| **Innovation** | 20% | Multimodal approach: audio energy + LLM semantics + computer vision |
| **Technical Execution** | 20% | Clean modular code, FastAPI backend, full README, error handling |
| **Presentation** | 15% | Demo video + documented architecture |

---

## 🧩 Limitations & Future Work

- **Processing time**: Whisper base on a 60-min video takes ~15 min. Use `tiny` for demos or `medium` for quality.
- **GPU acceleration**: Whisper is significantly faster on GPU. Set `CUDA_VISIBLE_DEVICES=0` if available.
- **Multi-speaker**: MediaPipe tracks the largest detected face. Future: speaker diarization.
- **Subtitles file**: Future: export `.srt`/`.vtt` caption files alongside videos.
- **Cloud deployment**: Future: deploy on Modal / Railway with background job queues.

---

## 🤝 Contributing

Pull requests welcome! Please open an issue first to discuss changes.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper)
- [Google Gemini](https://aistudio.google.com/)
- [Librosa](https://librosa.org/)
- [MediaPipe](https://mediapipe.dev/)
- [MoviePy](https://zulko.github.io/moviepy/)
- [Streamlit](https://streamlit.io/)
- [UnsaidTalks](https://www.unsaidtalks.com/) for organizing this hackathon

---

<div align="center">
  <strong>Built with ❤️ for the UnsaidTalks AttentionX AI Hackathon</strong><br>
  <a href="https://www.unsaidtalks.com">unsaidtalks.com</a>
</div>
