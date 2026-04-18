#!/usr/bin/env bash
# setup.sh — Quick setup for AttentionX
set -e

echo "⚡ AttentionX — Setup Script"
echo "================================"

# Check Python version
python3 --version || { echo "❌ Python 3 not found. Install Python 3.10+"; exit 1; }

# Check FFmpeg
ffmpeg -version &>/dev/null || {
  echo "⚠️  FFmpeg not found. Installing..."
  if command -v apt &>/dev/null; then
    sudo apt update && sudo apt install -y ffmpeg
  elif command -v brew &>/dev/null; then
    brew install ffmpeg
  else
    echo "❌ Please install FFmpeg manually: https://ffmpeg.org/download.html"
    exit 1
  fi
}

echo "✅ FFmpeg OK"

# Create virtual environment
if [ ! -d "venv" ]; then
  echo "📦 Creating virtual environment..."
  python3 -m venv venv
fi

# Activate
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip -q

# Install dependencies
echo "📦 Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt

# Setup .env
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "📝 Created .env — please add your GEMINI_API_KEY"
fi

# Create directories
mkdir -p output temp

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Add your Gemini API key to .env"
echo "     Get one free at: https://aistudio.google.com/"
echo ""
echo "  2. Run the app:"
echo "     source venv/bin/activate"
echo "     streamlit run app.py"
echo ""
echo "  OR run the API:"
echo "     uvicorn api:app --reload --port 8000"
