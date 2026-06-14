# yt-whisper-pipeline

Scripts to download, split, transcribe, and curate audio from YouTube videos (including unlisted ones). Run all phases in one command with `pipeline.sh`, or trigger each phase manually.

---

## Tech Stack

### [yt-dlp](https://github.com/yt-dlp/yt-dlp)
A feature-rich command-line audio/video downloader, fork of `youtube-dl` with active maintenance and extended format support. Used here to download both the video (mp4) and audio (mp3) from YouTube, including unlisted videos.

### [FFmpeg](https://ffmpeg.org/) / [ffprobe](https://ffmpeg.org/ffprobe.html)
Industry-standard multimedia framework for processing audio and video. `ffmpeg` handles splitting the mp3 into fixed-size segments; `ffprobe` reads the audio duration. Both are part of the same package.
- Docs: https://ffmpeg.org/documentation.html

### [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
A reimplementation of OpenAI's [Whisper](https://github.com/openai/whisper) using [CTranslate2](https://github.com/OpenNMT/CTranslate2), a highly optimized inference engine for Transformer models. Runs significantly faster than the original Whisper with lower memory usage, and supports `int8` quantization for CPU-only inference.

This pipeline uses the `large-v3` model — the most accurate Whisper variant, best suited for technical/lecture content in English.

| Model | Size | VRAM | Relative speed |
|---|---|---|---|
| `tiny` | 75 MB | ~1 GB | ~32× |
| `base` | 145 MB | ~1 GB | ~16× |
| `small` | 488 MB | ~2 GB | ~6× |
| `medium` | 1.5 GB | ~5 GB | ~2× |
| `large-v3` | 3.1 GB | ~10 GB | 1× |

> `large-v3` is downloaded automatically on first run and cached at `~/.cache/huggingface/hub/`.

- Original Whisper paper: https://arxiv.org/abs/2212.04356
- faster-whisper docs: https://github.com/SYSTRAN/faster-whisper#readme

---

## Getting Started

### 1. System dependencies

```bash
# Arch / CachyOS
sudo pacman -S ffmpeg python

# Ubuntu / Debian
sudo apt install ffmpeg python3 python3-venv
```

### 2. Clone the repo

```bash
git clone https://github.com/<your-username>/yt-whisper-pipeline.git
cd yt-whisper-pipeline
```

### 3. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> The Whisper `large-v3` model (~3.1 GB) is downloaded automatically the first time `transcribe.py` runs.

---

## Workflow

```
yt-whisper-pipeline/
├── app/
│   ├── pipeline.sh         ← full pipeline (one command)
│   ├── download.sh
│   ├── split.sh
│   ├── transcribe.py
│   └── curate.py
└── sessions/
    └── VIDEO_ID/           ← created automatically per video
        ├── video.mp4
        ├── audio.mp3
        ├── chunks/
        ├── transcriptions/
        ├── transcription_full.txt
        └── transcription_curated.txt
```

---

## Pipeline mode (recommended)

Run all 4 phases in sequence with a single command:

```bash
./app/pipeline.sh "<YouTube_URL>"
```

- Creates `sessions/<video_id>/` automatically
- Detects the downloaded MP3 without manual input
- Output: `sessions/<video_id>/transcription_curated.txt`

---

## Manual phases

Each script can also be run independently from inside a session folder.

#### Phase 1 — Download

```bash
mkdir "My Session" && cd "My Session"
../app/download.sh "<YouTube_URL>"
```

Downloads both the mp4 (video) and mp3 (audio) into the current folder.

---

### Phase 2 — Split

```bash
../app/split.sh "<file.mp3>"
```

Splits the mp3 into 30-minute chunks saved under `./chunks/`. Creates the folder if it does not exist.

---

### Phase 3 — Transcribe

```bash
python3 ../app/transcribe.py
```

Reads all `chunk_*.mp3` files from `./chunks/` and writes one `.txt` per chunk into `./transcriptions/`.

- Automatically uses GPU if available, falls back to CPU
- Automatically uses all available CPU threads
- **Already-transcribed chunks are skipped**, so the process can be safely interrupted and resumed

---

### Phase 4 — Curate

```bash
python3 ../app/curate.py
```

Reads all `chunk_*.txt` files from `./transcriptions/`, merges them, and runs a cleaning pipeline:

- Removes transcription noise and single-word artifacts
- Removes consecutive duplicate lines
- Collapses repeated filler phrases
- Joins word-per-line fragmentation into proper sentences
- Groups sentences into readable paragraphs

Produces two files in the current folder:
- `transcription_full.txt` — raw unedited merge of all chunks
- `transcription_curated.txt` — cleaned and formatted output

---

## Full Example

```bash
git clone https://github.com/<your-username>/yt-whisper-pipeline.git
cd yt-whisper-pipeline

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Pipeline mode
./app/pipeline.sh "https://youtu.be/VIDEO_ID"

# Or manual
mkdir "Week 1" && cd "Week 1"
../app/download.sh "https://youtu.be/VIDEO_ID"
../app/split.sh "Video Title [VIDEO_ID].mp3"
python3 ../app/transcribe.py
python3 ../app/curate.py
```
