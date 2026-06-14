#!/usr/bin/env bash
set -euo pipefail

URL="${1:?Usage: download.sh <YouTube_URL>}"

echo "==> Downloading mp4..."
yt-dlp \
    --format "bestvideo+bestaudio/best" \
    --merge-output-format mp4 \
    --output "%(title)s [%(id)s].%(ext)s" \
    "$URL"

echo ""
echo "==> Downloading mp3..."
yt-dlp \
    --format "bestaudio/best" \
    --extract-audio \
    --audio-format mp3 \
    --audio-quality 0 \
    --output "%(title)s [%(id)s].%(ext)s" \
    "$URL"

echo ""
echo "Done. Files saved in: $(pwd)"
