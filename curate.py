#!/usr/bin/env python3
import re
import sys
from pathlib import Path

TRANS_DIR = Path("./transcriptions")
FULL_OUT = Path("./transcription_full.txt")
CURATED_OUT = Path("./transcription_curated.txt")

NOISE = re.compile(
    r"^[,\s]*you[,\s]*$|^You$|^you\.$|^You\.$|"
    r"^escaped$|^Pro$|^about$|^here are$|^It$|^So,$|"
    r"^[,\.\s]+$|^\[.*\]$",
    re.IGNORECASE,
)

BREAK_CUES = re.compile(
    r"^(Okay[,\.]|So[,\.]|Now[,\.]|All right[,\.]|Let me|Remember|"
    r"So let|Now let|Let's|First|Second|Third|Next|Finally|"
    r"In summary|To summarize|Moving on|Back to)",
    re.IGNORECASE,
)

THANK_YOU = re.compile(r"^[Tt]hank\s+[Yy]ou[\.,]?\s*$")
TERMINAL = re.compile(r"[.!?]\s*$")


def merge_chunks(trans_dir: Path) -> list[str]:
    txts = sorted(trans_dir.glob("chunk_*.txt"))
    if not txts:
        print(f"Error: no chunk_*.txt files found in '{trans_dir}'.")
        sys.exit(1)
    lines = []
    for txt in txts:
        lines.extend(txt.read_text(encoding="utf-8").splitlines())
    return lines


def remove_noise(lines):
    return [l.strip() for l in lines if not NOISE.match(l.strip()) and l.strip()]


def remove_consecutive_duplicates(lines):
    out, prev = [], None
    for line in lines:
        nl = line.lower().strip()
        if nl != prev:
            out.append(line)
        prev = nl
    return out


def collapse_thank_you_runs(lines):
    out, i = [], 0
    while i < len(lines):
        if THANK_YOU.match(lines[i]):
            j = i
            while j < len(lines) and THANK_YOU.match(lines[j]):
                j += 1
            out.append("Thank you.") if j - i > 1 else out.append(lines[i])
            i = j
        else:
            out.append(lines[i])
            i += 1
    return out


def join_word_fragments(lines):
    def is_frag(l):
        return len(l.split()) <= 3 and not TERMINAL.search(l)

    out, i = [], 0
    while i < len(lines):
        j = i
        while j < len(lines) and is_frag(lines[j]):
            j += 1
        if j - i >= 5:
            chunk = " ".join(lines[i:j])
            sentences = re.split(r"(?<=[.!?])\s+", chunk.strip())
            out.extend(s.strip() for s in sentences if s.strip())
            i = j
        else:
            out.append(lines[i])
            i += 1
    return out


def group_into_paragraphs(sentences, target_size=4):
    paragraphs, buf = [], []

    def flush():
        if buf:
            paragraphs.append(" ".join(buf))
            buf.clear()

    for sent in sentences:
        s = sent.strip()
        if not s:
            flush()
            continue
        if BREAK_CUES.match(s) and buf:
            flush()
        buf.append(s)
        if len(buf) >= target_size and TERMINAL.search(s):
            flush()

    flush()
    return paragraphs


def main():
    if not TRANS_DIR.exists():
        print(f"Error: '{TRANS_DIR}' not found. Run from the session folder after transcribe.py.")
        sys.exit(1)

    print(f"Reading from: {TRANS_DIR}/")
    raw = merge_chunks(TRANS_DIR)
    print(f"Total lines (raw)    : {len(raw):,}")

    FULL_OUT.write_text("\n".join(raw), encoding="utf-8")
    print(f"Full transcript saved: {FULL_OUT}")

    lines = remove_noise(raw)
    print(f"After noise removal  : {len(lines):,}")

    lines = remove_consecutive_duplicates(lines)
    print(f"After dedup          : {len(lines):,}")

    lines = collapse_thank_you_runs(lines)
    print(f"After thank-you runs : {len(lines):,}")

    lines = join_word_fragments(lines)
    print(f"After fragment join  : {len(lines):,}")

    paragraphs = group_into_paragraphs(lines, target_size=4)
    print(f"Final paragraphs     : {len(paragraphs):,}")

    text = "\n\n".join(p for p in paragraphs if p.strip())
    CURATED_OUT.write_text(text, encoding="utf-8")
    print(f"Curated transcript   : {CURATED_OUT}")
    print(f"Size                 : {CURATED_OUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
