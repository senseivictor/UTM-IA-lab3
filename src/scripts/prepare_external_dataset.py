#!/usr/bin/env python
"""Prepare a filtered JSONL manifest from Common Voice Romanian TSV metadata."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import soundfile as sf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = PROJECT_ROOT / "src" / "models"
if str(MODELS_DIR) not in sys.path:
    sys.path.insert(0, str(MODELS_DIR))

from custom_asr.text import normalize_transcript  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsv", required=True, help="Common Voice TSV file such as train.tsv or validated.tsv.")
    parser.add_argument("--clips-dir", required=True, help="Directory containing Common Voice clips.")
    parser.add_argument("--output", required=True, help="Output JSONL manifest path.")
    parser.add_argument("--max-hours", type=float, default=3.0)
    parser.add_argument("--min-duration", type=float, default=1.5)
    parser.add_argument("--max-duration", type=float, default=12.0)
    return parser.parse_args()


def get_duration(audio_path: Path) -> float:
    info = sf.info(str(audio_path))
    return float(info.frames) / float(info.samplerate)


def main() -> None:
    args = parse_args()
    clips_dir = Path(args.clips_dir)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    kept_rows: list[dict] = []
    seen_audio: set[str] = set()
    seen_pairs: set[tuple[str, str]] = set()
    total_seconds = 0.0

    with Path(args.tsv).open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            relative_audio = row.get("path") or row.get("audio_filepath")
            raw_text = row.get("sentence") or row.get("text") or ""
            if not relative_audio:
                continue

            audio_path = (clips_dir / relative_audio).resolve()
            if not audio_path.exists():
                continue

            normalized = normalize_transcript(raw_text)
            if not normalized:
                continue

            audio_key = str(audio_path).lower()
            dedupe_key = (audio_key, normalized)
            if audio_key in seen_audio or dedupe_key in seen_pairs:
                continue

            try:
                duration = get_duration(audio_path)
            except Exception:
                continue

            if duration < args.min_duration or duration > args.max_duration:
                continue

            if total_seconds + duration > args.max_hours * 3600:
                break

            kept_rows.append(
                {
                    "audio_filepath": str(audio_path),
                    "duration": round(duration, 2),
                    "text": normalized,
                    "source": "common_voice_ro",
                }
            )
            seen_audio.add(audio_key)
            seen_pairs.add(dedupe_key)
            total_seconds += duration

    with output_path.open("w", encoding="utf-8") as handle:
        for row in kept_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Prepared {len(kept_rows)} samples")
    print(f"Total hours: {total_seconds / 3600:.2f}")
    print(f"Manifest: {output_path}")


if __name__ == "__main__":
    main()

