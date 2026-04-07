"""Custom CNN + BiGRU acoustic model trained with CTC loss."""

from __future__ import annotations

import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence


def _conv_out_length(lengths: torch.Tensor, kernel_size: int = 3, stride: int = 2, padding: int = 1) -> torch.Tensor:
    return torch.div(lengths + 2 * padding - (kernel_size - 1) - 1, stride, rounding_mode="floor") + 1


class ConvBiGRUCTC(nn.Module):
    """A compact ASR encoder suitable for local training on small GPUs."""

    def __init__(
        self,
        *,
        n_mels: int,
        vocab_size: int,
        hidden_size: int = 256,
        num_layers: int = 3,
        conv_dropout: float = 0.1,
        rnn_dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.n_mels = n_mels
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.reduced_freq = self._reduce_frequency_bins(n_mels)

        self.frontend = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Dropout(conv_dropout),
            nn.Conv2d(32, 64, kernel_size=3, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Dropout(conv_dropout),
        )
        self.encoder = nn.GRU(
            input_size=64 * self.reduced_freq,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=rnn_dropout if num_layers > 1 else 0.0,
            bidirectional=True,
        )
        self.classifier = nn.Linear(hidden_size * 2, vocab_size)

    @staticmethod
    def _reduce_frequency_bins(n_mels: int) -> int:
        dummy = torch.tensor([n_mels], dtype=torch.long)
        dummy = _conv_out_length(dummy)
        dummy = _conv_out_length(dummy)
        return int(dummy.item())

    def forward(self, features: torch.Tensor, feature_lengths: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        x = features.unsqueeze(1)
        x = self.frontend(x)
        batch_size, channels, reduced_freq, reduced_time = x.shape
        x = x.permute(0, 3, 1, 2).contiguous().view(batch_size, reduced_time, channels * reduced_freq)

        output_lengths = _conv_out_length(_conv_out_length(feature_lengths))
        packed = pack_padded_sequence(x, output_lengths.cpu(), batch_first=True, enforce_sorted=False)
        packed_output, _ = self.encoder(packed)
        encoded, _ = pad_packed_sequence(packed_output, batch_first=True)
        logits = self.classifier(encoded)
        return logits, output_lengths

