#!/usr/bin/env python
"""Build a character vocabulary JSON for the custom ASR model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = PROJECT_ROOT / "src" / "models"
if str(MODELS_DIR) not in sys.path:
    sys.path.insert(0, str(MODELS_DIR))

from custom_asr.text import CharTokenizer, build_vocabulary  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifests", nargs="+", help="Manifest JSONL files to scan.")
    parser.add_argument("--output", required=True, help="Destination vocab JSON path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    texts: list[str] = []
    for manifest_path in args.manifests:
        with Path(manifest_path).open("r", encoding="utf-8") as handle:
            for line in handle:
                sample = json.loads(line)
                texts.append(sample.get("text", ""))

    tokenizer = CharTokenizer(build_vocabulary(texts))
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tokenizer.save(output_path)

    print(f"Saved vocabulary with {tokenizer.size} tokens to: {output_path}")
    print(f"Tokens: {json.dumps(tokenizer.tokens, ensure_ascii=True)}")


if __name__ == "__main__":
    main()
