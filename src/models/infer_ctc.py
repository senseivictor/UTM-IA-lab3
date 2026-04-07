#!/usr/bin/env python
"""Run inference with the custom CTC ASR model on a single audio file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import torch

if sys.platform == "win32":
    import codecs

    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "strict")
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, "strict")

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from custom_asr import ConvBiGRUCTC, LogMelFeatureExtractor, ctc_greedy_decode, load_training_bundle  # noqa: E402
from custom_asr.data import load_audio_mono  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio_path", help="Audio file to transcribe.")
    parser.add_argument("--model-dir", default=str(PROJECT_ROOT / "models" / "custom_ctc_asr"))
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

    waveform = load_audio_mono(args.audio_path, features_cfg["sample_rate"])
    features = extractor.extract(waveform)
    mean = torch.tensor(feature_stats["mean"], dtype=torch.float32).unsqueeze(1)
    std = torch.tensor(feature_stats["std"], dtype=torch.float32).unsqueeze(1)
    features = (features - mean) / std

    model = ConvBiGRUCTC(
        n_mels=features_cfg["n_mels"],
        vocab_size=tokenizer.size,
        hidden_size=model_cfg["hidden_size"],
        num_layers=model_cfg["num_layers"],
    ).to(device)
    model.load_state_dict(bundle["model_state"])
    model.eval()

    with torch.no_grad():
        batch = features.unsqueeze(0).to(device)
        lengths = torch.tensor([features.shape[1]], dtype=torch.long, device=device)
        logits, output_lengths = model(batch, lengths)
        prediction = ctc_greedy_decode(logits, output_lengths, tokenizer)[0]

    print(prediction)


if __name__ == "__main__":
    main()
