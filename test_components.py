"""
test_components.py
──────────────────
Quick sanity-check for each AttentionX component.
Run this before the demo to catch import/config errors early.

Usage:
    python test_components.py
"""

import sys
import os

print("\n⚡ AttentionX — Component Test")
print("=" * 45)

# ── 1. Core imports ────────────────────────────────────────────────────────────
tests = []

def test(name, fn):
    try:
        fn()
        print(f"  ✅  {name}")
        tests.append((name, True, ""))
    except Exception as e:
        print(f"  ❌  {name}: {e}")
        tests.append((name, False, str(e)))


def check_import(module):
    __import__(module)

print("\n[1/4] Core library imports")
test("numpy",       lambda: check_import("numpy"))
test("scipy",       lambda: check_import("scipy"))
test("librosa",     lambda: check_import("librosa"))
test("cv2 (OpenCV)", lambda: check_import("cv2"))
test("mediapipe",   lambda: check_import("mediapipe"))
test("PIL (Pillow)", lambda: check_import("PIL"))
test("moviepy",     lambda: check_import("moviepy"))
test("whisper",     lambda: check_import("whisper"))
test("google.generativeai", lambda: check_import("google.generativeai"))
test("streamlit",   lambda: check_import("streamlit"))
test("fastapi",     lambda: check_import("fastapi"))

# ── 2. Project modules ────────────────────────────────────────────────────────
print("\n[2/4] Project modules")
test("config",                    lambda: check_import("config"))
test("processors.audio_analyzer", lambda: check_import("processors.audio_analyzer"))
test("processors.transcriber",    lambda: check_import("processors.transcriber"))
test("processors.ai_analyzer",    lambda: check_import("processors.ai_analyzer"))
test("processors.video_processor", lambda: check_import("processors.video_processor"))
test("utils.helpers",             lambda: check_import("utils.helpers"))

# ── 3. FFmpeg availability ─────────────────────────────────────────────────────
print("\n[3/4] System tools")
import subprocess
def check_ffmpeg():
    r = subprocess.run(["ffmpeg", "-version"], capture_output=True)
    assert r.returncode == 0, "ffmpeg not found in PATH"

test("ffmpeg", check_ffmpeg)

# ── 4. Whisper model load ──────────────────────────────────────────────────────
print("\n[4/4] Whisper model (tiny — quick check)")
def check_whisper():
    import whisper
    m = whisper.load_model("tiny")
    assert m is not None

test("whisper tiny model load", check_whisper)

# ── Summary ────────────────────────────────────────────────────────────────────
passed = sum(1 for _, ok, _ in tests if ok)
failed = sum(1 for _, ok, _ in tests if not ok)

print(f"\n{'='*45}")
print(f"Results: {passed} passed, {failed} failed")

if failed == 0:
    print("🎉 All components OK — AttentionX is ready to run!")
    print("\n  Start the app:  streamlit run app.py")
    print("  Start the API:  uvicorn api:app --reload")
else:
    print(f"\n⚠️  Fix the {failed} failing component(s) before running.")
    print("    Run:  pip install -r requirements.txt")
    sys.exit(1)
