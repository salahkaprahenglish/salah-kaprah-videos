#!/usr/bin/env bash
# Install what tools/make_short.py needs. Safe to run more than once.
set -e
pip install kokoro-onnx soundfile pillow edge-tts google-api-python-client --break-system-packages -q 2>&1 | grep -v WARNING || true
mkdir -p ~/models
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
  [ -s ~/models/$f ] || curl -sSL -o ~/models/$f "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
ls -la ~/models
# Remotion template (tools/render_video.py)
pip install cairosvg --break-system-packages -q 2>&1 | grep -v WARNING || true
(cd "$(dirname "$0")/../remotion" && npm install --no-audit --no-fund --silent) || echo "npm install failed: Remotion render unavailable, use make_short.py"
