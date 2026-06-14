#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from faster_whisper import WhisperModel
import ctranslate2

CHUNKS_DIR = Path("./chunks")
OUT_DIR = Path("./transcriptions")


def detect_device():
    if ctranslate2.get_cuda_device_count() > 0:
        return "cuda", "float16"
    return "cpu", "int8"


def main():
    if not CHUNKS_DIR.exists():
        print(f"Error: '{CHUNKS_DIR}' not found. Run from the session folder after split.sh.")
        sys.exit(1)

    chunks = sorted(CHUNKS_DIR.glob("chunk_*.mp3"))
    if not chunks:
        print(f"Error: no chunk_*.mp3 files found in '{CHUNKS_DIR}'.")
        sys.exit(1)

    OUT_DIR.mkdir(exist_ok=True)

    total = len(chunks)
    already_done = sum(1 for c in chunks if (OUT_DIR / f"{c.stem}.txt").exists())
    pending = total - already_done

    print(f"Chunks found : {total}")
    print(f"Already done : {already_done} (will skip)")
    print(f"To transcribe: {pending}")

    if pending == 0:
        print("\nNothing to do.")
        return

    device, compute_type = detect_device()
    cpu_threads = os.cpu_count() or 4

    print(f"\nDevice       : {device} ({compute_type})")
    if device == "cpu":
        print(f"CPU threads  : {cpu_threads}")
    print(f"Loading Whisper model large-v3...")
    model = WhisperModel(
        "large-v3",
        device=device,
        compute_type=compute_type,
        cpu_threads=cpu_threads,
    )
    print("Model loaded.\n")

    for i, chunk in enumerate(chunks, 1):
        out_txt = OUT_DIR / f"{chunk.stem}.txt"

        if out_txt.exists():
            print(f"[{i}/{total}] Skip : {chunk.name}")
            continue

        print(f"[{i}/{total}] Transcribing: {chunk.name} ...")
        segments, _ = model.transcribe(str(chunk), language="en", beam_size=5)

        with open(out_txt, "w") as f:
            for seg in segments:
                text = seg.text.strip()
                print(f"  [{seg.start:6.1f}s -> {seg.end:6.1f}s]  {text}")
                f.write(text + "\n")

        print(f"         -> {out_txt}")

    print(f"\nDone. Transcriptions saved in '{OUT_DIR}/'")


if __name__ == "__main__":
    main()
