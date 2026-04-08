#!/usr/bin/env python
"""Evaluate the custom CTC ASR model on a JSONL manifest."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from custom_asr import (  # noqa: E402
    ASRDataset,
    ConvBiGRUCTC,
    LogMelFeatureExtractor,
    asr_collate_fn,
    compute_error_rates,
    ctc_greedy_decode,
    load_manifest_entries,
    load_training_bundle,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", default=str(PROJECT_ROOT / "models" / "custom_ctc_asr"))
    parser.add_argument("--manifest", default=str(PROJECT_ROOT / "src" / "data" / "manifests" / "test_manifest.jsonl"))
    parser.add_argument("--output-file", default=str(PROJECT_ROOT / "results" / "predictions_custom_ctc.json"))
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--num-workers", type=int, default=0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    bundle = load_training_bundle(args.model_dir, map_location=device)
    config = bundle["config"]
    tokenizer = bundle["tokenizer"]
    feature_stats = bundle["feature_stats"]

    features_cfg = config["features"]
    model_cfg = config["model"]

    extractor = LogMelFeatureExtractor(
        sample_rate=features_cfg["sample_rate"],
        n_fft=features_cfg["n_fft"],
        hop_length=features_cfg["hop_length"],
        win_length=features_cfg["win_length"],
        n_mels=features_cfg["n_mels"],
    )
    dataset = ASRDataset(
        load_manifest_entries([args.manifest], project_root=PROJECT_ROOT),
        tokenizer=tokenizer,
        extractor=extractor,
        feature_stats=feature_stats,
        apply_augmentation=False,
    )
    loader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers,
        collate_fn=asr_collate_fn,
        pin_memory=torch.cuda.is_available(),
    )

    model = ConvBiGRUCTC(
        n_mels=features_cfg["n_mels"],
        vocab_size=tokenizer.size,
        hidden_size=model_cfg["hidden_size"],
        num_layers=model_cfg["num_layers"],
    ).to(device)
    model.load_state_dict(bundle["model_state"])
    model.eval()

    criterion = nn.CTCLoss(blank=tokenizer.blank_id, zero_infinity=True)
    losses: list[float] = []
    references: list[str] = []
    predictions: list[str] = []
    audio_paths: list[str] = []

    with torch.no_grad():
        for batch in loader:
            features = batch["features"].to(device)
            feature_lengths = batch["feature_lengths"].to(device)
            logits, output_lengths = model(features, feature_lengths)
            log_probs = logits.log_softmax(dim=-1).transpose(0, 1)
            loss = criterion(log_probs, batch["targets"].to(device), output_lengths.cpu(), batch["target_lengths"].cpu())
            losses.append(float(loss.item()))

            batch_predictions = ctc_greedy_decode(logits, output_lengths, tokenizer)
            predictions.extend(batch_predictions)
            references.extend(batch["texts"])
            audio_paths.extend(batch["audio_paths"])

    wer_score, cer_score = compute_error_rates(references, predictions)
    payload = {
        "checkpoint": str(bundle["checkpoint_path"]),
        "metrics": {
            "loss": sum(losses) / max(len(losses), 1),
            "wer": wer_score,
            "cer": cer_score,
        },
        "predictions": [
            {
                "audio_path": audio_path,
                "reference": reference,
                "prediction": prediction,
            }
            for audio_path, reference, prediction in zip(audio_paths, references, predictions)
        ],
    }

    output_path = Path(args.output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=" * 80)
    print("CUSTOM CTC EVALUATION")
    print("=" * 80)
    print(f"Manifest: {args.manifest}")
    print(f"Checkpoint: {bundle['checkpoint_path']}")
    print(f"Loss: {payload['metrics']['loss']:.4f}")
    print(f"WER: {wer_score:.2f}%")
    print(f"CER: {cer_score:.2f}%")
    print(f"Saved predictions to: {output_path}")


if __name__ == "__main__":
    main()

