"""Text normalization and character-level tokenization helpers."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Iterable

CEDILLA_TO_COMMA = str.maketrans({
    "ş": "ș",
    "ţ": "ț",
    "Ş": "Ș",
    "Ţ": "Ț",
})

ALLOWED_CHARACTERS = set(" abcdefghijklmnopqrstuvwxyzăâîșț0123456789")
BLANK_TOKEN = "<blank>"


def normalize_transcript(text: str) -> str:
    """Normalize transcript text according to the project rules."""
    if text is None:
        return ""

    lowered = text.translate(CEDILLA_TO_COMMA).lower().strip()
    normalized_chars: list[str] = []
    for char in lowered:
        if char in ALLOWED_CHARACTERS:
            normalized_chars.append(char)
            continue

        category = unicodedata.category(char)
        if char.isspace() or category.startswith(("P", "S", "C")):
            normalized_chars.append(" ")
        else:
            normalized_chars.append(" ")

    collapsed = re.sub(r"\s+", " ", "".join(normalized_chars)).strip()
    return collapsed


def build_vocabulary(texts: Iterable[str]) -> list[str]:
    """Build a deterministic vocabulary, reserving index 0 for CTC blank."""
    characters = set()
    for text in texts:
        normalized = normalize_transcript(text)
        characters.update(normalized)

    if " " in characters:
        characters.remove(" ")
        ordered = [" "] + sorted(characters)
    else:
        ordered = sorted(characters)

    return [BLANK_TOKEN] + ordered


class CharTokenizer:
    """Character-level tokenizer for CTC-based ASR."""

    def __init__(self, tokens: list[str]) -> None:
        if not tokens or tokens[0] != BLANK_TOKEN:
            raise ValueError(f"Vocabulary must start with {BLANK_TOKEN!r}.")
        self.tokens = tokens
        self.token_to_id = {token: index for index, token in enumerate(tokens)}
        self.blank_id = self.token_to_id[BLANK_TOKEN]

    @classmethod
    def from_path(cls, path: str | Path) -> "CharTokenizer":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(data["tokens"])

    def to_dict(self) -> dict:
        return {"tokens": self.tokens}

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    def encode(self, text: str, *, strict: bool = True) -> list[int]:
        normalized = normalize_transcript(text)
        encoded: list[int] = []
        for char in normalized:
            token_id = self.token_to_id.get(char)
            if token_id is None:
                if strict:
                    raise ValueError(f"Character {char!r} is missing from the vocabulary.")
                continue
            encoded.append(token_id)
        return encoded

    def decode(self, token_ids: Iterable[int], *, remove_blank: bool = True) -> str:
        characters: list[str] = []
        for token_id in token_ids:
            if remove_blank and token_id == self.blank_id:
                continue
            if token_id < 0 or token_id >= len(self.tokens):
                continue
            characters.append(self.tokens[token_id])
        return "".join(characters).replace(BLANK_TOKEN, "")

    @property
    def size(self) -> int:
        return len(self.tokens)

