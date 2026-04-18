import os
from dotenv import load_dotenv

load_dotenv()

# ── API Keys ──────────────────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL   = "gemini-1.5-flash"

# ── Whisper ───────────────────────────────────────────────────────────────────
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")

# ── Video output dimensions ───────────────────────────────────────────────────
TARGET_W = 1080   # 9:16 short-form width
TARGET_H = 1920   # 9:16 short-form height

# ── Clip settings ─────────────────────────────────────────────────────────────
MAX_CLIPS         = int(os.getenv("MAX_CLIPS", 5))
CLIP_MIN_DURATION = int(os.getenv("CLIP_MIN_DURATION", 30))
CLIP_MAX_DURATION = int(os.getenv("CLIP_MAX_DURATION", 90))

# ── Directories ───────────────────────────────────────────────────────────────
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output")
TEMP_DIR   = os.getenv("TEMP_DIR",   "temp")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR,   exist_ok=True)

# ── Caption styling ───────────────────────────────────────────────────────────
HOOK_FONT_SIZE    = 58
CAPTION_FONT_SIZE = 50
HOOK_COLOR        = (255, 220, 0)    # Bright yellow for hook
CAPTION_COLOR     = (255, 255, 255)  # White for captions
HIGHLIGHT_COLOR   = (255, 100, 30)   # Orange for current word

# ── Font search paths (cross-platform) ───────────────────────────────────────
FONT_PATHS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",      # Linux
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",          # macOS
    "C:/Windows/Fonts/arialbd.ttf",                               # Windows
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]

FONT_PATHS_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "C:/Windows/Fonts/arial.ttf",
]
