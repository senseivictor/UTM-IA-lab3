"""Checkpoint and bundle helpers for the custom ASR pipeline."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch

from .text import CharTokenizer


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def save_training_bundle(
    *,
    output_dir: str | Path,
    checkpoint_name: str,
    model_state: dict[str, Any],
    config: dict[str, Any],
    vocab: CharTokenizer,
    feature_stats: dict[str, Any],
    history: list[dict[str, Any]] | None = None,
) -> Path:
    """Persist checkpoint, config, vocab, and normalization stats together."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    checkpoint_path = output_dir / checkpoint_name
    torch.save(
        {
            "model_state": model_state,
            "config": config,
            "feature_stats": feature_stats,
            "tokens": vocab.tokens,
            "history": history or [],
        },
        checkpoint_path,
    )

    _write_json(output_dir / "config.json", config)
    _write_json(output_dir / "normalization_stats.json", feature_stats)
    vocab.save(output_dir / "vocab.json")
    if history is not None:
        _write_json(output_dir / "history.json", {"epochs": history})
    return checkpoint_path


def load_training_bundle(model_dir_or_checkpoint: str | Path, *, map_location: str | torch.device = "cpu") -> dict[str, Any]:
    """Load a checkpoint bundle from either a directory or a direct checkpoint path."""
    path = Path(model_dir_or_checkpoint)
    checkpoint_path = path / "best_model.pt" if path.is_dir() else path
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    payload = torch.load(checkpoint_path, map_location=map_location)
    payload["checkpoint_path"] = checkpoint_path

    model_dir = checkpoint_path.parent
    vocab_path = model_dir / "vocab.json"
    if vocab_path.exists():
        payload["tokenizer"] = CharTokenizer.from_path(vocab_path)
    else:
        payload["tokenizer"] = CharTokenizer(payload["tokens"])

    stats_path = model_dir / "normalization_stats.json"
    if stats_path.exists():
        payload["feature_stats"] = json.loads(stats_path.read_text(encoding="utf-8"))
    return payload

