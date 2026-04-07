"""Manifest loading, audio loading, and dataset helpers for custom ASR."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import librosa
import torch
from torch.nn.utils.rnn import pad_sequence
from torch.utils.data import Dataset

from .features import LogMelFeatureExtractor, apply_spec_augment
from .text import CharTokenizer, normalize_transcript


@dataclass(slots=True)
class ManifestEntry:
    """A single training/evaluation sample."""

    audio_path: str
    text: str
    duration: float
    source_manifest: str


def resolve_audio_path(audio_filepath: str, project_root: str | Path) -> str:
    """Resolve relative manifest paths against the project root."""
    audio_path = Path(audio_filepath)
    if audio_path.is_absolute():
        return str(audio_path)
    return str((Path(project_root) / audio_path).resolve())


def load_manifest_entries(
    manifest_paths: Iterable[str | Path],
    *,
    project_root: str | Path,
    min_duration: float | None = None,
    max_duration: float | None = None,
    dedupe: bool = False,
) -> list[ManifestEntry]:
    """Load one or more JSONL manifests into ManifestEntry instances."""
    entries: list[ManifestEntry] = []
    seen_pairs: set[tuple[str, str]] = set()

    for manifest_path in manifest_paths:
        manifest_path = Path(manifest_path)
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest not found: {manifest_path}")

        with manifest_path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                raw = line.strip()
                if not raw:
                    continue
                sample = json.loads(raw)
                text = normalize_transcript(sample.get("text", ""))
                if not text:
                    continue

                duration = float(sample.get("duration", 0.0) or 0.0)
                if min_duration is not None and duration < min_duration:
                    continue
                if max_duration is not None and duration > max_duration:
                    continue

                audio_path = resolve_audio_path(sample["audio_filepath"], project_root)
                entry = ManifestEntry(
                    audio_path=audio_path,
                    text=text,
                    duration=duration,
                    source_manifest=f"{manifest_path}:{line_number}",
                )

                if dedupe:
                    dedupe_key = (entry.audio_path.lower(), entry.text)
                    if dedupe_key in seen_pairs:
                        continue
                    seen_pairs.add(dedupe_key)

                entries.append(entry)

    return entries


def validate_audio_paths(entries: Iterable[ManifestEntry]) -> list[str]:
    """Return a list of audio paths that do not exist."""
    missing = []
    for entry in entries:
        if not Path(entry.audio_path).exists():
            missing.append(entry.audio_path)
    return missing


def load_audio_mono(audio_path: str, sample_rate: int) -> torch.Tensor:
    """Load a waveform as mono float32 at the requested sample rate."""
    waveform, _ = librosa.load(audio_path, sr=sample_rate, mono=True)
    if waveform.size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    return torch.from_numpy(waveform).float()


def estimate_feature_stats(
    entries: list[ManifestEntry],
    *,
    extractor: LogMelFeatureExtractor,
    max_samples: int = 128,
) -> dict[str, list[float]]:
    """Estimate mean/std statistics over log-Mel features from train data."""
    if not entries:
        raise ValueError("Cannot estimate feature statistics without training entries.")

    sample_count = min(len(entries), max_samples)
    sum_vec = torch.zeros(extractor.n_mels, dtype=torch.float32)
    sq_sum_vec = torch.zeros(extractor.n_mels, dtype=torch.float32)
    total_frames = 0

    for entry in entries[:sample_count]:
        waveform = load_audio_mono(entry.audio_path, extractor.sample_rate)
        features = extractor.extract(waveform).cpu()
        sum_vec += features.sum(dim=1)
        sq_sum_vec += features.pow(2).sum(dim=1)
        total_frames += int(features.shape[1])

    mean = sum_vec / max(total_frames, 1)
    variance = (sq_sum_vec / max(total_frames, 1)) - mean.pow(2)
    std = torch.sqrt(torch.clamp(variance, min=1e-6))
    return {
        "mean": mean.tolist(),
        "std": std.tolist(),
        "num_samples": sample_count,
        "num_frames": total_frames,
    }


class ASRDataset(Dataset):
    """Dataset that loads audio, computes log-Mel features, and tokenizes text."""

    def __init__(
        self,
        entries: list[ManifestEntry],
        *,
        tokenizer: CharTokenizer,
        extractor: LogMelFeatureExtractor,
        feature_stats: dict[str, list[float]] | None = None,
        apply_augmentation: bool = False,
    ) -> None:
        self.entries = entries
        self.tokenizer = tokenizer
        self.extractor = extractor
        self.apply_augmentation = apply_augmentation
        self.feature_mean = None
        self.feature_std = None
        if feature_stats is not None:
            self.feature_mean = torch.tensor(feature_stats["mean"], dtype=torch.float32)
            self.feature_std = torch.tensor(feature_stats["std"], dtype=torch.float32)

    def __len__(self) -> int:
        return len(self.entries)

    def __getitem__(self, index: int) -> dict:
        entry = self.entries[index]
        waveform = load_audio_mono(entry.audio_path, self.extractor.sample_rate)
        features = self.extractor.extract(waveform)

        if self.feature_mean is not None and self.feature_std is not None:
            features = (features - self.feature_mean.unsqueeze(1)) / self.feature_std.unsqueeze(1)

        if self.apply_augmentation:
            features = apply_spec_augment(features)

        token_ids = torch.tensor(self.tokenizer.encode(entry.text), dtype=torch.long)
        if token_ids.numel() == 0:
            raise ValueError(f"Normalized transcript became empty for {entry.audio_path}")

        return {
            "features": features,
            "feature_length": torch.tensor(features.shape[1], dtype=torch.long),
            "token_ids": token_ids,
            "target_length": torch.tensor(token_ids.numel(), dtype=torch.long),
            "text": entry.text,
            "audio_path": entry.audio_path,
            "duration": entry.duration,
        }


def asr_collate_fn(batch: list[dict]) -> dict:
    """Pad feature sequences and concatenate targets for CTCLoss."""
    if not batch:
        raise ValueError("Cannot collate an empty batch.")

    feature_tensors = [sample["features"].transpose(0, 1) for sample in batch]
    padded_features = pad_sequence(feature_tensors, batch_first=True, padding_value=0.0)
    padded_features = padded_features.transpose(1, 2).contiguous()

    feature_lengths = torch.stack([sample["feature_length"] for sample in batch]).long()
    target_lengths = torch.stack([sample["target_length"] for sample in batch]).long()
    targets = torch.cat([sample["token_ids"] for sample in batch]).long()

    return {
        "features": padded_features,
        "feature_lengths": feature_lengths,
        "targets": targets,
        "target_lengths": target_lengths,
        "texts": [sample["text"] for sample in batch],
        "audio_paths": [sample["audio_path"] for sample in batch],
        "durations": [sample["duration"] for sample in batch],
    }

