#!/usr/bin/env bash
# Build the Design A welcome loop videos for one Sunday.
#   _design/welcome-slide/build-loop.sh [YYYY-MM-DD]    (default: next Sunday)
# Needs build.sh to have run once (for the emblem and QR code), plus ffmpeg.
# "This week" comes from data/events.json, so rerun after the ChurchSuite sync each week.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
B="$HERE/build"
OUT="$B/out"
L="$B/loop"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
PY="$HERE/.venv/bin/python"

[ -f "$B/qr.svg" ] && [ -x "$PY" ] || { echo "Run build.sh first"; exit 1; }
command -v ffmpeg >/dev/null || { echo "Needs ffmpeg (brew install ffmpeg)"; exit 1; }

mkdir -p "$L" "$OUT"
cp "$HERE/templates/loop.html" "$B/"
"$PY" -I "$HERE/scripts/loop_data.py" "$REPO/data/events.json" "$B/loop-data.js" ${1:-}

echo "Text layers"
for s in welcome newhere week frame quiet; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1.3061225 \
    --default-background-color=00000000 --window-size=1470,827 --virtual-time-budget=6000 \
    --screenshot="$L/loop-$s.png" "file://$B/loop.html?scene=$s" 2>/dev/null
done

echo "Videos"
"$PY" -I "$HERE/scripts/make_loop.py" "$L" "$OUT/A-Hero_Welcome-loop.mp4" main
"$PY" -I "$HERE/scripts/make_loop.py" "$L" "$OUT/A-Hero_Quiet-loop.mp4" quiet
ffmpeg -v error -y -i "$OUT/A-Hero_Welcome-loop.mp4" -frames:v 1 "$OUT/A-Hero_Welcome-loop-poster.png"

echo "Done: $OUT/A-Hero_Welcome-loop.mp4"
