#!/usr/bin/env python
"""Train a custom Romanian ASR model from scratch with CTC loss."""

from __future__ import annotations

import argparse
import contextlib
import json
import random
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from custom_asr import (  # noqa: E402
    ASRDataset,
    CharTokenizer,
    ConvBiGRUCTC,
    LogMelFeatureExtractor,
    asr_collate_fn,
    build_vocabulary,
    compute_error_rates,
    ctc_greedy_decode,
    estimate_feature_stats,
    load_training_bundle,
    load_manifest_entries,
    save_training_bundle,
)
from custom_asr.data import validate_audio_paths  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-manifest", default=str(PROJECT_ROOT / "src" / "data" / "manifests" / "train_manifest.jsonl"))
    parser.add_argument("--val-manifest", default=str(PROJECT_ROOT / "src" / "data" / "manifests" / "val_manifest.jsonl"))
    parser.add_argument("--test-manifest", default=str(PROJECT_ROOT / "src" / "data" / "manifests" / "test_manifest.jsonl"))
    parser.add_argument("--extra-train-manifest", action="append", default=[], help="Optional extra train manifest(s), e.g. Common Voice RO.")
    parser.add_argument("--output-dir", default=str(PROJECT_ROOT / "models" / "custom_ctc_asr"))
    parser.add_argument("--sample-rate", type=int, default=16000)
    parser.add_argument("--n-fft", type=int, default=400)
    parser.add_argument("--hop-length", type=int, default=160)
    parser.add_argument("--win-length", type=int, default=400)
    parser.add_argument("--n-mels", type=int, default=40)
    parser.add_argument("--hidden-size", type=int, default=256)
    parser.add_argument("--num-layers", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--grad-accum-steps", type=int, default=2)
    parser.add_argument("--max-epochs", type=int, default=35)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--gradient-clip", type=float, default=1.0)
    parser.add_argument("--early-stopping-patience", type=int, default=6)
    parser.add_argument("--num-workers", type=int, default=0)
    parser.add_argument("--max-stat-samples", type=int, default=128)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--resume-from", help="Path to an existing bundle directory or checkpoint to continue training from.")
    parser.add_argument("--disable-augment", action="store_true", help="Disable SpecAugment during training.")
    parser.add_argument("--blank-bias", type=float, default=-2.0, help="Initial bias applied to the blank logit.")
    parser.add_argument("--smoke-test", action="store_true", help="Overfit a tiny subset to validate the pipeline.")
    parser.add_argument("--smoke-train-samples", type=int, default=32)
    return parser.parse_args()


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def get_device() -> tuple[torch.device, bool]:
    use_cuda = torch.cuda.is_available()
    return torch.device("cuda" if use_cuda else "cpu"), use_cuda


def make_feature_extractor(args: argparse.Namespace) -> LogMelFeatureExtractor:
    return LogMelFeatureExtractor(
        sample_rate=args.sample_rate,
        n_fft=args.n_fft,
        hop_length=args.hop_length,
        win_length=args.win_length,
        n_mels=args.n_mels,
    )


def move_batch_to_device(batch: dict, device: torch.device) -> dict:
    return {
        "features": batch["features"].to(device),
        "feature_lengths": batch["feature_lengths"].to(device),
        "targets": batch["targets"].to(device),
        "target_lengths": batch["target_lengths"].to(device),
        "texts": batch["texts"],
        "audio_paths": batch["audio_paths"],
        "durations": batch["durations"],
    }


def evaluate_model(
    model: ConvBiGRUCTC,
    loader: DataLoader,
    criterion: nn.CTCLoss,
    tokenizer: CharTokenizer,
    device: torch.device,
) -> dict:
    model.eval()
    losses: list[float] = []
    references: list[str] = []
    predictions: list[str] = []

    with torch.no_grad():
        for batch in loader:
            batch = move_batch_to_device(batch, device)
            logits, output_lengths = model(batch["features"], batch["feature_lengths"])
            log_probs = logits.log_softmax(dim=-1).transpose(0, 1)
            loss = criterion(
                log_probs,
                batch["targets"],
                output_lengths.cpu(),
                batch["target_lengths"].cpu(),
            )
            losses.append(float(loss.item()))
            predictions.extend(ctc_greedy_decode(logits, output_lengths, tokenizer))
            references.extend(batch["texts"])

    wer_score, cer_score = compute_error_rates(references, predictions)
    return {
        "loss": float(np.mean(losses)) if losses else 0.0,
        "wer": wer_score,
        "cer": cer_score,
        "references": references,
        "predictions": predictions,
    }


def train_one_epoch(
    model: ConvBiGRUCTC,
    loader: DataLoader,
    criterion: nn.CTCLoss,
    optimizer: torch.optim.Optimizer,
    scaler: torch.amp.GradScaler,
    device: torch.device,
    *,
    use_amp: bool,
    grad_accum_steps: int,
    gradient_clip: float,
) -> float:
    model.train()
    losses: list[float] = []
    optimizer.zero_grad(set_to_none=True)

    autocast_ctx = (lambda: torch.amp.autocast("cuda")) if use_amp else contextlib.nullcontext

    for step, batch in enumerate(loader, start=1):
        batch = move_batch_to_device(batch, device)
        with autocast_ctx():
            logits, output_lengths = model(batch["features"], batch["feature_lengths"])
            log_probs = logits.log_softmax(dim=-1).transpose(0, 1)
            loss = criterion(
                log_probs,
                batch["targets"],
                output_lengths.cpu(),
                batch["target_lengths"].cpu(),
            )
            loss = loss / grad_accum_steps

        scaler.scale(loss).backward()

        if step % grad_accum_steps == 0 or step == len(loader):
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), gradient_clip)
            scaler.step(optimizer)
            scaler.update()
            optimizer.zero_grad(set_to_none=True)

        losses.append(float(loss.item() * grad_accum_steps))

    return float(np.mean(losses)) if losses else 0.0


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    device, use_cuda = get_device()
    use_amp = use_cuda

    print("=" * 80)
    print("CUSTOM ROMANIAN ASR TRAINING (CTC, FROM SCRATCH)")
    print("=" * 80)
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Device: {device}")
    print(f"CUDA available: {use_cuda}")
    print(f"Mixed precision: {use_amp}")

    train_entries = load_manifest_entries(
        [args.train_manifest, *args.extra_train_manifest],
        project_root=PROJECT_ROOT,
        dedupe=True,
    )
    val_entries = load_manifest_entries([args.val_manifest], project_root=PROJECT_ROOT)
    test_entries = load_manifest_entries([args.test_manifest], project_root=PROJECT_ROOT)

    if args.smoke_test:
        print("Smoke test enabled: using a tiny subset and shared train/val samples.")
        train_entries = sorted(train_entries, key=lambda entry: (entry.duration, len(entry.text)))[: args.smoke_train_samples]
        val_entries = train_entries[: max(1, min(8, len(train_entries)))]

    missing = validate_audio_paths([*train_entries, *val_entries, *test_entries])
    if missing:
        preview = "\n".join(missing[:10])
        raise FileNotFoundError(f"Missing audio files detected ({len(missing)} total):\n{preview}")

    extractor = make_feature_extractor(args)
    history: list[dict] = []
    model_state = None
    best_val_cer = float("inf")

    if args.resume_from:
        bundle = load_training_bundle(args.resume_from, map_location="cpu")
        tokenizer = bundle["tokenizer"]
        feature_stats = bundle["feature_stats"]
        model_state = bundle["model_state"]
        history = list(bundle.get("history", []))
        if history:
            best_val_cer = min(item.get("val_cer", float("inf")) for item in history)
        print(f"Resuming from: {bundle['checkpoint_path']}")
        print(f"Existing epochs in history: {len(history)}")
        print(f"Best previous val CER: {best_val_cer:.2f}%")
    else:
        tokenizer = CharTokenizer(build_vocabulary([entry.text for entry in [*train_entries, *val_entries, *test_entries]]))
        feature_stats = estimate_feature_stats(train_entries, extractor=extractor, max_samples=args.max_stat_samples)

    train_dataset = ASRDataset(
        train_entries,
        tokenizer=tokenizer,
        extractor=extractor,
        feature_stats=feature_stats,
        apply_augmentation=(not args.smoke_test) and (not args.disable_augment),
    )
    val_dataset = ASRDataset(
        val_entries,
        tokenizer=tokenizer,
        extractor=extractor,
        feature_stats=feature_stats,
        apply_augmentation=False,
    )

    loader_kwargs = {
        "batch_size": args.batch_size,
        "num_workers": args.num_workers,
        "collate_fn": asr_collate_fn,
        "pin_memory": use_cuda,
    }
    train_loader = DataLoader(train_dataset, shuffle=True, **loader_kwargs)
    val_loader = DataLoader(val_dataset, shuffle=False, **loader_kwargs)

    model = ConvBiGRUCTC(
        n_mels=args.n_mels,
        vocab_size=tokenizer.size,
        hidden_size=args.hidden_size,
        num_layers=args.num_layers,
    ).to(device)
    if model_state is not None:
        model.load_state_dict(model_state)
    else:
        with torch.no_grad():
            model.classifier.bias[tokenizer.blank_id] = args.blank_bias
    criterion = nn.CTCLoss(blank=tokenizer.blank_id, zero_infinity=True)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=args.weight_decay)
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    patience_counter = 0
    start_epoch = len(history) + 1

    config = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project_root": str(PROJECT_ROOT),
        "manifests": {
            "train": args.train_manifest,
            "extra_train": args.extra_train_manifest,
            "val": args.val_manifest,
            "test": args.test_manifest,
        },
        "features": {
            "sample_rate": args.sample_rate,
            "n_fft": args.n_fft,
            "hop_length": args.hop_length,
            "win_length": args.win_length,
            "n_mels": args.n_mels,
        },
        "model": {
            "hidden_size": args.hidden_size,
            "num_layers": args.num_layers,
            "vocab_size": tokenizer.size,
        },
        "training": {
            "batch_size": args.batch_size,
            "grad_accum_steps": args.grad_accum_steps,
            "max_epochs": args.max_epochs,
            "learning_rate": args.learning_rate,
            "weight_decay": args.weight_decay,
            "gradient_clip": args.gradient_clip,
            "early_stopping_patience": args.early_stopping_patience,
            "num_workers": args.num_workers,
            "mixed_precision": use_amp,
            "seed": args.seed,
            "resume_from": args.resume_from,
            "disable_augment": args.disable_augment,
            "blank_bias": args.blank_bias,
            "smoke_test": args.smoke_test,
        },
    }

    for epoch in range(start_epoch, start_epoch + args.max_epochs):
        train_loss = train_one_epoch(
            model,
            train_loader,
            criterion,
            optimizer,
            scaler,
            device,
            use_amp=use_amp,
            grad_accum_steps=args.grad_accum_steps,
            gradient_clip=args.gradient_clip,
        )
        val_metrics = evaluate_model(model, val_loader, criterion, tokenizer, device)

        epoch_metrics = {
            "epoch": epoch,
            "train_loss": train_loss,
            "val_loss": val_metrics["loss"],
            "val_wer": val_metrics["wer"],
            "val_cer": val_metrics["cer"],
        }
        history.append(epoch_metrics)

        print(
            f"Epoch {epoch:02d}/{start_epoch + args.max_epochs - 1} | "
            f"train_loss={train_loss:.4f} | val_loss={val_metrics['loss']:.4f} | "
            f"val_WER={val_metrics['wer']:.2f}% | val_CER={val_metrics['cer']:.2f}%"
        )

        if val_metrics["cer"] < best_val_cer:
            best_val_cer = val_metrics["cer"]
            patience_counter = 0
            save_training_bundle(
                output_dir=output_dir,
                checkpoint_name="best_model.pt",
                model_state=model.state_dict(),
                config=config,
                vocab=tokenizer,
                feature_stats=feature_stats,
                history=history,
            )
            sample_preview = list(zip(val_metrics["references"][:3], val_metrics["predictions"][:3]))
            (output_dir / "best_preview.json").write_text(
                json.dumps(sample_preview, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        else:
            patience_counter += 1

        if patience_counter >= args.early_stopping_patience:
            print(f"Early stopping triggered after {epoch} epochs.")
            break

    print(f"Best validation CER: {best_val_cer:.2f}%")
    print(f"Saved bundle: {output_dir / 'best_model.pt'}")


if __name__ == "__main__":
    main()
