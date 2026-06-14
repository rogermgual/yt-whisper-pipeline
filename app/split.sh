#!/usr/bin/env bash
set -euo pipefail

MP3="${1:?Usage: split.sh <file.mp3>}"

if [[ ! -f "$MP3" ]]; then
    echo "Error: file not found: $MP3"
    exit 1
fi

CHUNK_DURATION=1800  # 30 minutes
CHUNKS_DIR="./chunks"

mkdir -p "$CHUNKS_DIR"

DURATION=$(ffprobe -v error \
    -show_entries format=duration \
    -of default=noprint_wrappers=1:nokey=1 \
    "$MP3")

HOURS=$(awk "BEGIN {printf \"%.2f\", $DURATION / 3600}")
echo "File    : $MP3"
echo "Duration: ${HOURS}h"
echo ""
echo "==> Splitting into 30-min chunks → $CHUNKS_DIR/"

ffmpeg -y -i "$MP3" \
    -f segment \
    -segment_time "$CHUNK_DURATION" \
    -c copy \
    "$CHUNKS_DIR/chunk_%03d.mp3"

COUNT=$(find "$CHUNKS_DIR" -name "chunk_*.mp3" | wc -l)
echo ""
echo "Done. Created $COUNT chunks in $CHUNKS_DIR/"
