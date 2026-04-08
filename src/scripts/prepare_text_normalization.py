#!/usr/bin/env python
"""Audit and optionally export normalized manifests for the custom ASR pipeline."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = PROJECT_ROOT / "src" / "models"
if str(MODELS_DIR) not in sys.path:
    sys.path.insert(0, str(MODELS_DIR))

from custom_asr.text import normalize_transcript  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifests", nargs="+", help="Input JSONL manifest(s).")
    parser.add_argument("--output-dir", help="Optional directory for normalized JSONL copies.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    for manifest_path in args.manifests:
        manifest = Path(manifest_path)
        changed = 0
        kept = 0
        rows: list[dict] = []

        with manifest.open("r", encoding="utf-8") as handle:
            for line in handle:
                sample = json.loads(line)
                original = sample.get("text", "")
                normalized = normalize_transcript(original)
                if normalized != original:
                    changed += 1
                if normalized:
                    sample["text"] = normalized
                    kept += 1
                    rows.append(sample)

        print(f"{manifest}: kept={kept}, changed={changed}")

        if output_dir:
            destination = output_dir / manifest.name
            with destination.open("w", encoding="utf-8") as handle:
                for row in rows:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"  wrote normalized copy -> {destination}")


if __name__ == "__main__":
    main()

