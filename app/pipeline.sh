#!/usr/bin/env bash
set -euo pipefail

URL="${1:?Usage: pipeline.sh <YouTube_URL>}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPTS_DIR="$REPO_ROOT/app"

VIDEO_ID=$(yt-dlp --get-id "$URL")
SESSION_DIR="$REPO_ROOT/sessions/$VIDEO_ID"

echo "==> Session: $SESSION_DIR"
mkdir -p "$SESSION_DIR"

# ── Step 1: Download ──────────────────────────────────────────────────────────
echo ""
echo "── [1/4] Download ───────────────────────────────────────────────────────"
pushd "$SESSION_DIR" > /dev/null
bash "$SCRIPTS_DIR/download.sh" "$URL"
popd > /dev/null

# ── Step 2: Split ─────────────────────────────────────────────────────────────
echo ""
echo "── [2/4] Split ──────────────────────────────────────────────────────────"
MP3=$(find "$SESSION_DIR" -maxdepth 1 -name "*.mp3" | head -n 1)
if [[ -z "$MP3" ]]; then
    echo "Error: no MP3 found in $SESSION_DIR after download."
    exit 1
fi
echo "MP3: $MP3"
pushd "$SESSION_DIR" > /dev/null
bash "$SCRIPTS_DIR/split.sh" "$MP3"
popd > /dev/null

# ── Step 3: Transcribe ────────────────────────────────────────────────────────
echo ""
echo "── [3/4] Transcribe ─────────────────────────────────────────────────────"
pushd "$SESSION_DIR" > /dev/null
python3 "$SCRIPTS_DIR/transcribe.py"
popd > /dev/null

# ── Step 4: Curate ────────────────────────────────────────────────────────────
echo ""
echo "── [4/4] Curate ─────────────────────────────────────────────────────────"
pushd "$SESSION_DIR" > /dev/null
python3 "$SCRIPTS_DIR/curate.py"
popd > /dev/null

echo ""
echo "==> Pipeline complete."
echo "    Session : $SESSION_DIR"
echo "    Output  : $SESSION_DIR/transcription_curated.txt"
