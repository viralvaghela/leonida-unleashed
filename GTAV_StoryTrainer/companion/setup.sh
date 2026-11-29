#!/usr/bin/env bash
# One-time setup for the AI companion: a Python venv, its packages, and the Kokoro voice model (~115 MB).
set -euo pipefail
cd "$(dirname "$0")"

need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing: $1 ($2)"; MISSING=1; }; }
MISSING=0
need python3 "install Python 3.11 or newer"
need pw-play "PipeWire - voices are played through it"
need pw-record "PipeWire - your microphone"
need ffplay "ffmpeg - your music in the car"
[ "$MISSING" = 1 ] && { echo "Install the above, then run this again."; exit 1; }

[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
mkdir -p kokoro
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
  [ -s "kokoro/$f" ] || { echo "Downloading $f..."; curl -L --fail -o "kokoro/$f" "$base/$f"; }
done

command -v claude >/dev/null 2>&1 || echo "Note: the default AI provider uses the 'claude' CLI. Install it, or pick another provider in game (Dating > AI & Voice > AI Provider)."
echo "Done. Start the companion with ./run.sh"
