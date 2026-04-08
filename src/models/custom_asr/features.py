"""Feature extraction and augmentation utilities for custom ASR."""

from __future__ import annotations

import random

import librosa
import torch


class LogMelFeatureExtractor:
    """Compute log-Mel spectrograms with torch.stft and a librosa Mel filterbank."""

    def __init__(
        self,
        *,
        sample_rate: int = 16000,
        n_fft: int = 400,
        hop_length: int = 160,
        win_length: int = 400,
        n_mels: int = 40,
    ) -> None:
        self.sample_rate = sample_rate
        self.n_fft = n_fft
        self.hop_length = hop_length
        self.win_length = win_length
        self.n_mels = n_mels
        mel_basis = librosa.filters.mel(
            sr=sample_rate,
            n_fft=n_fft,
            n_mels=n_mels,
            fmin=0.0,
            fmax=sample_rate / 2,
        )
        self.mel_basis = torch.tensor(mel_basis, dtype=torch.float32)
        self.window = torch.hann_window(win_length)

    def extract(self, waveform: torch.Tensor) -> torch.Tensor:
        """Return a [n_mels, time] log-Mel spectrogram."""
        if waveform.dim() != 1:
            waveform = waveform.reshape(-1)

        device = waveform.device
        mel_basis = self.mel_basis.to(device)
        window = self.window.to(device)

        stft = torch.stft(
            waveform,
            n_fft=self.n_fft,
            hop_length=self.hop_length,
            win_length=self.win_length,
            window=window,
            center=True,
            return_complex=True,
        )
        power = stft.abs().pow(2.0)
        mel = torch.matmul(mel_basis, power)
        return torch.log(torch.clamp(mel, min=1e-5))


def apply_spec_augment(
    features: torch.Tensor,
    *,
    time_masks: int = 2,
    freq_masks: int = 1,
    max_time_mask_pct: float = 0.08,
    max_freq_mask_bins: int = 6,
) -> torch.Tensor:
    """Apply simple SpecAugment directly on a [n_mels, time] tensor."""
    augmented = features.clone()
    _, time_steps = augmented.shape
    freq_bins = augmented.shape[0]

    max_time_mask = max(1, int(time_steps * max_time_mask_pct))
    for _ in range(time_masks):
        if time_steps <= 1:
            break
        width = random.randint(1, min(max_time_mask, time_steps))
        start = random.randint(0, max(0, time_steps - width))
        augmented[:, start : start + width] = 0.0

    for _ in range(freq_masks):
        if freq_bins <= 1:
            break
        width = random.randint(1, min(max_freq_mask_bins, freq_bins))
        start = random.randint(0, max(0, freq_bins - width))
        augmented[start : start + width, :] = 0.0

    return augmented

