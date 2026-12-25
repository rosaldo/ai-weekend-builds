#!/usr/bin/env python3
"""recordings/*.m4a and friends become transcripts/*.txt, on this machine.

    python3 transcribe.py               the small.en model, about 480 MB, downloaded once
    python3 transcribe.py -m base.en    about 145 MB, faster, more mistakes
    python3 transcribe.py -m small      the same size, for languages other than English
"""
import argparse
from pathlib import Path

AUDIO = {".m4a", ".mp3", ".wav", ".aac", ".flac", ".ogg", ".webm", ".mp4", ".mov"}


def main():
    parser = argparse.ArgumentParser(description="Transcribe recordings locally")
    parser.add_argument("-d", dest="root", type=Path, default=Path(__file__).resolve().parent,
                        help="folder that holds recordings/ and transcripts/")
    parser.add_argument("-m", dest="model", default="small.en", help="Whisper model size")
    args = parser.parse_args()

    out = args.root / "transcripts"
    out.mkdir(parents=True, exist_ok=True)
    waiting = [p for p in sorted((args.root / "recordings").glob("*"))
               if p.suffix.lower() in AUDIO and not (out / f"{p.stem}.txt").exists()]
    if not waiting:
        print("nothing new in recordings/")
        return

    from faster_whisper import WhisperModel     # imported late so the check above is instant
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    for path in waiting:
        print(f"{path.name} ...", flush=True)
        segments, info = model.transcribe(str(path), vad_filter=True)
        lines = []
        for part in segments:       # the work happens here, piece by piece
            minutes, seconds = divmod(int(part.start), 60)
            lines.append(f"[{minutes:02d}:{seconds:02d}] {part.text.strip()}")
        # Written only once it is complete, so a stopped run starts that file again.
        (out / f"{path.stem}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"  {info.duration / 60:.1f} minutes, wrote transcripts/{path.stem}.txt")


if __name__ == "__main__":
    main()
