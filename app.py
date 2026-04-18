"""
app.py
──────
AttentionX — Automated Content Repurposing Engine
Streamlit frontend: upload a long-form video → get viral short clips.
"""

import os
import time
import tempfile
import threading
from pathlib import Path

import streamlit as st

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="AttentionX — AI Content Repurposing",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Import fonts */
  @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap');

  html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
  }

  /* Background */
  .stApp { background: #080810; }
  .stApp > header { background: transparent; }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d0d1a 0%, #080810 100%);
    border-right: 1px solid #1a1a2e;
  }

  /* Hide hamburger & footer */
  #MainMenu, footer { visibility: hidden; }

  /* Upload area */
  [data-testid="stFileUploader"] {
    border: 2px dashed #FF6B35 !important;
    border-radius: 16px !important;
    background: rgba(255,107,53,0.05) !important;
  }

  /* Cards */
  .clip-card {
    background: linear-gradient(135deg, #0f0f1f 0%, #141428 100%);
    border: 1px solid #222240;
    border-radius: 16px;
    padding: 24px;
    margin: 12px 0;
    transition: border-color 0.2s;
  }
  .clip-card:hover { border-color: #FF6B35; }

  /* Hook text */
  .hook-text {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 800;
    color: #FFD700;
    letter-spacing: 0.02em;
    line-height: 1.3;
    margin: 8px 0 4px 0;
  }

  /* Insight text */
  .insight-text {
    color: #8888bb;
    font-size: 0.9rem;
    line-height: 1.5;
  }

  /* Badge */
  .badge {
    display: inline-block;
    background: rgba(255,107,53,0.15);
    color: #FF6B35;
    border: 1px solid rgba(255,107,53,0.3);
    border-radius: 999px;
    padding: 2px 12px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    margin-right: 6px;
  }

  /* Hero section */
  .hero {
    text-align: center;
    padding: 48px 0 32px 0;
  }
  .hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FF6B35 0%, #FFD700 50%, #FF6B35 100%);
    background-size: 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmer 3s linear infinite;
    margin: 0;
    line-height: 1.1;
  }
  @keyframes shimmer {
    0%   { background-position: 200% center; }
    100% { background-position: -200% center; }
  }
  .hero-sub {
    color: #6666aa;
    font-size: 1.1rem;
    margin-top: 12px;
  }

  /* Step indicator */
  .step-row {
    display: flex;
    gap: 8px;
    align-items: center;
    margin: 6px 0;
    color: #aaaacc;
    font-size: 0.9rem;
  }
  .step-done { color: #4CAF50; }
  .step-active { color: #FF6B35; font-weight: 600; }

  /* Metrics */
  [data-testid="metric-container"] {
    background: #0f0f1f;
    border: 1px solid #1a1a2e;
    border-radius: 12px;
    padding: 16px !important;
  }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, #FF6B35 0%, #FF8C42 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 1rem;
    padding: 0.6rem 1.6rem;
    transition: opacity 0.2s, transform 0.1s;
  }
  .stButton > button:hover {
    opacity: 0.9;
    transform: translateY(-1px);
  }

  /* Progress bar */
  .stProgress > div > div > div {
    background: linear-gradient(90deg, #FF6B35, #FFD700) !important;
  }

  /* Slider */
  .stSlider [data-baseweb="slider"] { margin-top: 4px; }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] {
    background: #0f0f1f;
    border-radius: 10px;
    padding: 4px;
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #6666aa;
    font-weight: 500;
  }
  .stTabs [aria-selected="true"] {
    background: rgba(255,107,53,0.15) !important;
    color: #FF6B35 !important;
  }

  /* Divider */
  hr { border-color: #1a1a2e; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Session state helpers
# ─────────────────────────────────────────────────────────────────────────────

def _init_state():
    defaults = {
        "processing":    False,
        "results":       None,
        "error":         None,
        "transcript":    None,
        "audio_peaks":   None,
        "video_info":    None,
        "step":          0,   # 0=idle, 1=transcribing, 2=AI, 3=clips, 4=done
        "step_label":    "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 8px 0'>
      <span style='font-family:Syne,sans-serif;font-size:1.4rem;font-weight:800;
                   color:#FF6B35'>⚡ AttentionX</span>
      <div style='color:#444466;font-size:0.75rem;margin-top:2px'>
        AI Content Repurposing Engine
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("### 🔑 API Key")
    gemini_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        placeholder="AIza...",
        help="Get yours free at https://aistudio.google.com/",
        value=os.getenv("GEMINI_API_KEY", ""),
    )
    if gemini_key:
        st.success("✓ API key set", icon="🔐")

    st.markdown("---")
    st.markdown("### ⚙️ Settings")

    n_clips = st.slider(
        "Number of clips to generate",
        min_value=1, max_value=7, value=3,
        help="Each clip will be 45-90 seconds long.",
    )

    whisper_model = st.selectbox(
        "Whisper model (speed vs accuracy)",
        options=["tiny", "base", "small", "medium"],
        index=1,
        help=(
            "tiny = fastest (~3× speed), medium = most accurate (~0.5× speed). "
            "`base` is the best balance for most use-cases."
        ),
    )

    target_format = st.selectbox(
        "Output format",
        ["9:16 Vertical (TikTok/Reels)", "1:1 Square (Instagram)"],
        index=0,
    )

    st.markdown("---")
    st.markdown("### ℹ️ How It Works")
    st.markdown("""
    <div style='color:#555577;font-size:0.82rem;line-height:1.7'>
    1. 🎙 <b>Transcribe</b> audio with Whisper<br>
    2. 📊 <b>Detect</b> energy peaks with Librosa<br>
    3. 🤖 <b>Analyze</b> best moments with Gemini<br>
    4. 🎬 <b>Smart-crop</b> + face tracking<br>
    5. 📝 <b>Render</b> karaoke captions + hook
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Hero header
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("""
<div class='hero'>
  <div class='hero-title'>⚡ ATTENTIONX</div>
  <div class='hero-sub'>
    Drop a 60-minute lecture. Get 5 viral clips. Powered by GenAI.
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")


# ─────────────────────────────────────────────────────────────────────────────
# Upload & Settings
# ─────────────────────────────────────────────────────────────────────────────

col_upload, col_info = st.columns([3, 2], gap="large")

with col_upload:
    st.markdown("### 📤 Upload Your Video")
    uploaded = st.file_uploader(
        "Drag & drop a long-form video here",
        type=["mp4", "mov", "avi", "mkv", "webm"],
        help="Max 2 GB. Supported: MP4, MOV, AVI, MKV, WebM.",
    )

    if uploaded:
        st.markdown(f"""
        <div style='margin-top:12px'>
          <span class='badge'>📁 {uploaded.name}</span>
          <span class='badge'>{uploaded.size / 1024 / 1024:.1f} MB</span>
        </div>
        """, unsafe_allow_html=True)

with col_info:
    st.markdown("### 🎯 What You'll Get")
    st.markdown("""
    <div style='display:flex;flex-direction:column;gap:10px;margin-top:4px'>
      <div class='clip-card' style='padding:14px 18px'>
        <span style='font-size:1.4rem'>🎭</span>
        <span style='color:#eeeeff;font-weight:600;margin-left:8px'>Emotional Peaks Detected</span>
        <div class='insight-text' style='margin-top:4px'>
          Librosa + AI finds where passion spikes
        </div>
      </div>
      <div class='clip-card' style='padding:14px 18px'>
        <span style='font-size:1.4rem'>📱</span>
        <span style='color:#eeeeff;font-weight:600;margin-left:8px'>Smart 9:16 Crop</span>
        <div class='insight-text' style='margin-top:4px'>
          Face-tracking keeps speaker centered
        </div>
      </div>
      <div class='clip-card' style='padding:14px 18px'>
        <span style='font-size:1.4rem'>✍️</span>
        <span style='color:#eeeeff;font-weight:600;margin-left:8px'>Karaoke Captions</span>
        <div class='insight-text' style='margin-top:4px'>
          Word-level timing + viral hook headline
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Process button
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("---")

col_btn, col_warn = st.columns([1, 2])
with col_btn:
    process_clicked = st.button(
        "⚡ Generate Clips",
        use_container_width=True,
        disabled=st.session_state.processing,
    )

with col_warn:
    if not gemini_key:
        st.warning("⚠️  Enter your Gemini API key in the sidebar to proceed.", icon="🔑")
    if not uploaded:
        st.info("☝️  Upload a video to get started.", icon="📹")


# ─────────────────────────────────────────────────────────────────────────────
# Processing pipeline
# ─────────────────────────────────────────────────────────────────────────────

if process_clicked and uploaded and gemini_key:
    st.session_state.processing = True
    st.session_state.results    = None
    st.session_state.error      = None

    # Determine target dimensions
    if "1:1" in target_format:
        tw, th = 1080, 1080
    else:
        tw, th = 1080, 1920

    progress_bar  = st.progress(0)
    status_area   = st.empty()
    log_area      = st.empty()

    def update_status(msg: str, pct: float):
        progress_bar.progress(min(1.0, pct))
        status_area.markdown(
            f"<div style='color:#FF6B35;font-weight:600;font-size:1rem;"
            f"margin:8px 0'>{msg}</div>",
            unsafe_allow_html=True,
        )

    try:
        import config
        from processors.audio_analyzer import extract_audio, analyze_audio
        from processors.transcriber    import transcribe_video
        from processors.ai_analyzer    import analyze_with_gemini
        from processors.video_processor import process_clip
        from utils.helpers             import get_video_info, sanitize_filename

        # ── Save upload to temp file ──────────────────────────────────────────
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=Path(uploaded.name).suffix,
        ) as tmp_vid:
            tmp_vid.write(uploaded.read())
            video_path = tmp_vid.name

        update_status("🎬  Loading video info…", 0.02)
        info = get_video_info(video_path)
        duration = info.get("duration_seconds", 0)

        log_area.markdown(f"""
        <div style='color:#444466;font-size:0.85rem'>
          📐 {info.get('width')}×{info.get('height')} &nbsp;|&nbsp;
          ⏱ {int(duration//60)}m {int(duration%60)}s &nbsp;|&nbsp;
          🎞 {info.get('fps',0):.1f} fps
        </div>
        """, unsafe_allow_html=True)

        # ── Extract audio ─────────────────────────────────────────────────────
        update_status("🎙  Extracting audio…", 0.05)
        audio_path = video_path + "_audio.wav"
        extract_audio(video_path, audio_path)

        # ── Audio analysis ────────────────────────────────────────────────────
        update_status("📊  Analyzing audio energy peaks…", 0.10)
        audio_peaks = analyze_audio(audio_path, n_peaks=20)

        # ── Whisper transcription ─────────────────────────────────────────────
        update_status(
            f"📝  Transcribing with Whisper ({whisper_model})…  "
            f"(may take {int(duration/60*2+1)} min for this video)",
            0.15,
        )
        transcript_data = transcribe_video(audio_path, model_size=whisper_model)

        update_status("🤖  Sending transcript to Gemini AI…", 0.50)

        # ── Gemini AI analysis ────────────────────────────────────────────────
        clips_meta = analyze_with_gemini(
            transcript=transcript_data["text"],
            segments=transcript_data["segments"],
            api_key=gemini_key,
            n_clips=n_clips,
            total_duration=duration,
            audio_peaks=audio_peaks,
        )

        if not clips_meta:
            st.error("❌  Gemini returned no clips. Check your API key or try again.")
            st.stop()

        update_status(f"✅  AI identified {len(clips_meta)} high-impact moments!", 0.55)

        # ── Process each clip ─────────────────────────────────────────────────
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        output_paths = []

        for i, clip in enumerate(clips_meta):
            clip_label = clip.get("title", f"clip_{i+1}")
            safe_name  = sanitize_filename(clip_label)
            out_path   = os.path.join(config.OUTPUT_DIR, f"attentionx_{i+1}_{safe_name}.mp4")

            base_pct = 0.55 + (i / len(clips_meta)) * 0.40

            def cb(frac, base=base_pct, total=len(clips_meta)):
                update_status(
                    f"🎬  Rendering clip {i+1}/{total}: «{clip_label}»…",
                    base + frac * (0.40 / total),
                )

            process_clip(
                video_path=video_path,
                output_path=out_path,
                start=clip["start"],
                end=clip["end"],
                hook=clip.get("hook", ""),
                words=transcript_data["words"],
                target_w=tw,
                target_h=th,
                progress_callback=cb,
            )
            output_paths.append(out_path)

        # ── Store results ─────────────────────────────────────────────────────
        st.session_state.results      = list(zip(clips_meta, output_paths))
        st.session_state.transcript   = transcript_data
        st.session_state.audio_peaks  = audio_peaks
        st.session_state.video_info   = info
        st.session_state.processing   = False

        update_status("🎉  All clips ready!", 1.0)

        # Clean up temp audio
        if os.path.exists(audio_path):
            os.remove(audio_path)

    except Exception as e:
        st.session_state.processing = False
        st.session_state.error      = str(e)
        st.error(f"❌  Error: {e}")
        st.exception(e)


# ─────────────────────────────────────────────────────────────────────────────
# Results display
# ─────────────────────────────────────────────────────────────────────────────

if st.session_state.results:
    st.markdown("---")
    st.markdown("""
    <div style='font-family:Syne,sans-serif;font-size:1.8rem;font-weight:800;
                color:#eeeeff;margin:24px 0 16px 0'>
      🎬 Your Viral Clips Are Ready
    </div>
    """, unsafe_allow_html=True)

    # Tabs: Results | Transcript | Audio Analysis
    tab_clips, tab_transcript, tab_audio = st.tabs(
        ["📱 Clips", "📝 Transcript", "📊 Audio Analysis"]
    )

    with tab_clips:
        for i, (meta, out_path) in enumerate(st.session_state.results):
            duration_s = meta["end"] - meta["start"]
            m, s = int(duration_s // 60), int(duration_s % 60)

            with st.container():
                st.markdown(f"""
                <div class='clip-card'>
                  <div style='display:flex;justify-content:space-between;align-items:flex-start'>
                    <div>
                      <span class='badge'>Clip {i+1}</span>
                      <span class='badge'>⏱ {m}:{s:02d}</span>
                      <span class='badge'>
                        🕐 {int(meta['start']//60)}:{int(meta['start']%60):02d}
                        →
                        {int(meta['end']//60)}:{int(meta['end']%60):02d}
                      </span>
                    </div>
                  </div>
                  <div class='hook-text'>"{meta.get('hook', '')}"</div>
                  <div class='insight-text'>{meta.get('insight', '')}</div>
                </div>
                """, unsafe_allow_html=True)

                col_dl, col_prev = st.columns([1, 3])
                with col_dl:
                    if os.path.exists(out_path):
                        with open(out_path, "rb") as f:
                            st.download_button(
                                label=f"⬇ Download Clip {i+1}",
                                data=f.read(),
                                file_name=os.path.basename(out_path),
                                mime="video/mp4",
                                key=f"dl_{i}",
                                use_container_width=True,
                            )

                with col_prev:
                    if os.path.exists(out_path):
                        st.video(out_path)

    with tab_transcript:
        if st.session_state.transcript:
            td = st.session_state.transcript
            st.markdown(f"**Detected language:** `{td.get('language', 'en')}`")
            st.markdown(f"**Total segments:** `{len(td.get('segments', []))}`")
            st.markdown(f"**Total words:** `{len(td.get('words', []))}`")
            st.markdown("---")
            st.text_area(
                "Full Transcript",
                value=td.get("text", ""),
                height=400,
                disabled=True,
            )

    with tab_audio:
        if st.session_state.audio_peaks:
            peaks = st.session_state.audio_peaks
            st.markdown(f"**Detected {len(peaks)} high-energy moments**")
            peak_rows = []
            for p in peaks:
                t = p["timestamp"]
                peak_rows.append({
                    "Timestamp": f"{int(t//60):02d}:{t%60:05.2f}",
                    "Energy Score": f"{p['score']:.3f}",
                    "Suggested Clip Start": f"{int(p['clip_start']//60):02d}:{p['clip_start']%60:05.2f}",
                    "Suggested Clip End": f"{int(p['clip_end']//60):02d}:{p['clip_end']%60:05.2f}",
                })
            import pandas as pd
            st.dataframe(pd.DataFrame(peak_rows), use_container_width=True)

    st.markdown("---")
    st.markdown("""
    <div style='text-align:center;color:#333355;font-size:0.8rem;padding:16px'>
      Built with ❤️ for UnsaidTalks AttentionX AI Hackathon •
      <a href='https://www.unsaidtalks.com' style='color:#FF6B35'>unsaidtalks.com</a>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Idle state: show sample output cards
# ─────────────────────────────────────────────────────────────────────────────

elif not st.session_state.processing:
    st.markdown("---")
    st.markdown("""
    <div style='text-align:center;color:#444466;padding:32px;'>
      <div style='font-size:3rem;margin-bottom:12px'>🎯</div>
      <div style='font-family:Syne,sans-serif;font-size:1.3rem;
                  color:#6666aa;font-weight:700'>
        Upload a video to get started
      </div>
      <div style='color:#333355;margin-top:8px;font-size:0.9rem'>
        Works best with lectures, podcasts, interviews, workshops, and mentorship sessions.
      </div>
    </div>

    <div style='display:grid;grid-template-columns:repeat(3,1fr);gap:16px;
                max-width:800px;margin:24px auto'>
      <div class='clip-card' style='text-align:center'>
        <div style='font-size:2rem'>⏱</div>
        <div style='color:#eeeeff;font-weight:600;margin:8px 0 4px'>Save Hours</div>
        <div class='insight-text'>
          No more scrubbing through footage manually
        </div>
      </div>
      <div class='clip-card' style='text-align:center'>
        <div style='font-size:2rem'>🚀</div>
        <div style='color:#eeeeff;font-weight:600;margin:8px 0 4px'>Go Viral</div>
        <div class='insight-text'>
          AI picks the moments with the highest emotional impact
        </div>
      </div>
      <div class='clip-card' style='text-align:center'>
        <div style='font-size:2rem'>📲</div>
        <div style='color:#eeeeff;font-weight:600;margin:8px 0 4px'>Platform-Ready</div>
        <div class='insight-text'>
          9:16 vertical, captioned, hook headline — done
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
