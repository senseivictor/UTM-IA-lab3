"""Decoding and evaluation metrics for CTC ASR."""

from __future__ import annotations

from typing import Iterable

import torch
from jiwer import cer, wer

from .text import CharTokenizer, normalize_transcript


def ctc_greedy_decode(logits: torch.Tensor, lengths: torch.Tensor, tokenizer: CharTokenizer) -> list[str]:
    """Greedy CTC decode over a batch of logits."""
    predictions = logits.argmax(dim=-1)
    decoded_texts: list[str] = []

    for sequence, length in zip(predictions, lengths):
        collapsed: list[int] = []
        prev_token = None
        for token_id in sequence[: int(length)].tolist():
            if token_id == tokenizer.blank_id:
                prev_token = None
                continue
            if prev_token == token_id:
                continue
            collapsed.append(token_id)
            prev_token = token_id
        decoded_texts.append(normalize_transcript(tokenizer.decode(collapsed)))

    return decoded_texts


def compute_error_rates(references: Iterable[str], predictions: Iterable[str]) -> tuple[float, float]:
    """Return WER and CER percentages."""
    references = [normalize_transcript(text) for text in references]
    predictions = [normalize_transcript(text) for text in predictions]
    if not references:
        return 0.0, 0.0
    return wer(references, predictions) * 100.0, cer(references, predictions) * 100.0

