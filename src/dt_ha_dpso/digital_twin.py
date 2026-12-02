"""Two-layer GRU Network Digital Twin (Eq. 5-6).

Input per UE: Hw x 5 sequence of [x_hat, y_hat, dx_hat, dy_hat, gamma_echo].
Two stacked GRU layers -> LayerNorm -> two linear read-out heads that predict
the next-slot UE position and the per-UAV LoS probabilities.
"""

from __future__ import annotations

import numpy as np
import torch
from torch import nn

from .config import Config

# Scale factors for the normalised GRU input / residual read-out.
POS_SCALE_M = 100.0
SNR_SCALE = 10.0


class DigitalTwin(nn.Module):
    """Psi_DT(.; vartheta_DT) of Eq. (5)."""

    def __init__(self, cfg: Config):
        super().__init__()
        self.cfg = cfg
        self.gru = nn.GRU(input_size=5, hidden_size=cfg.dt.hidden,
                          num_layers=cfg.dt.layers, batch_first=True)
        self.norm = nn.LayerNorm(cfg.dt.hidden)
        self.pos_head = nn.Linear(cfg.dt.hidden, 3)
        self.los_head = nn.Linear(cfg.dt.hidden, cfg.physical.n_uav)

        # Residual read-out: start as a pure persistence predictor (z_pred =
        # last observed position) and let the GRU learn the correction.  Without
        # this the untrained head predicts absolute coordinates ~hundreds of
        # metres off, which makes the warm-start channel meaningless.
        nn.init.zeros_(self.pos_head.weight)
        nn.init.zeros_(self.pos_head.bias)

    def forward(self, seq: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """seq: [B, Hw, 5] -> (z_pred [B,3], los_logits [B,U]).

        The sequence is centred on its last observed position and scaled before
        entering the GRU; the head predicts a metric offset added back to that
        anchor.  Mathematically this is still Eq. (5)'s one-step predictor, just
        in a numerically conditioned parameterisation.
        """
        assert seq.dim() == 3 and seq.shape[-1] == 5
        ref = seq[:, -1, :3]
        inp = torch.cat([
            (seq[..., :2] - ref[:, None, :2]) / POS_SCALE_M,
            seq[..., 2:4] / POS_SCALE_M,
            seq[..., 4:5] / SNR_SCALE,
        ], dim=-1)
        out, _ = self.gru(inp)
        h = self.norm(out[:, -1])
        return ref + self.pos_head(h) * POS_SCALE_M, self.los_head(h)


def build_sequence(pos_hist: np.ndarray, snr_hist: np.ndarray,
                   window: int) -> np.ndarray:
    """Build the Hw x 5 NDT input.

    Parameters
    ----------
    pos_hist : [K, T, 3] noisy ISAC position observations up to the current slot
    snr_hist : [K, T]    corresponding echo SNRs
    window   : Hw

    For t < Hw the missing history is padded by constant-velocity kinematic
    extrapolation (Sec. II-B), not by zeros, so the first-order differences
    stay consistent.
    """
    pos = np.asarray(pos_hist, dtype=np.float64)
    snr = np.asarray(snr_hist, dtype=np.float64)
    K, T, _ = pos.shape
    if T < window:
        pad = window - T
        if T >= 2:
            vel = pos[:, 1, :] - pos[:, 0, :]
        else:
            vel = np.zeros((K, 3))
        back = np.stack([pos[:, 0, :] - (i + 1) * vel for i in range(pad)],
                        axis=1)                       # [K,pad,3]
        pos = np.concatenate([back, pos], axis=1)
        snr_pad = np.repeat(snr[:, :1], pad, axis=1)
        snr = np.concatenate([snr_pad, snr], axis=1)
        T = window

    pos = pos[:, -window:, :]
    snr = snr[:, -window:]

    d = np.zeros_like(pos)
    d[:, 1:, :] = pos[:, 1:, :] - pos[:, :-1, :]
    feat = np.stack([pos[..., 0], pos[..., 1], d[..., 0], d[..., 1], snr],
                    axis=-1)                      # [K,Hw,5]
    return feat.astype(np.float32)


def kinematic_mse(pred_seq: torch.Tensor, target: torch.Tensor,
                  lambda_kin: float) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Eq. (6): MSE + lambda_kin * second-difference (kinematic) regulariser.

    pred_seq : [B, 3, 3] predictions for (t-2, t-1, t)
    target   : [B, 3]    observation at t
    """
    data = ((pred_seq[:, 2] - target) ** 2).mean()
    accel = pred_seq[:, 2] - 2.0 * pred_seq[:, 1] + pred_seq[:, 0]
    kin = (accel ** 2).mean()
    return data + lambda_kin * kin, data, kin


@torch.no_grad()
def predict(model: DigitalTwin, pos_hist: np.ndarray, snr_hist: np.ndarray,
            window: int) -> tuple[np.ndarray, np.ndarray]:
    """Run the NDT on numpy histories; returns (z_pred [K,3], p_los [K,U])."""
    seq = build_sequence(pos_hist, snr_hist, window)
    z, los = model(torch.from_numpy(seq))
    return z.numpy(), torch.sigmoid(los).numpy()


def constant_velocity_extrapolation(pos_hist: np.ndarray) -> np.ndarray:
    """Cold-start fallback used when no NDT weights are available."""
    pos = np.asarray(pos_hist, dtype=float)
    if pos.shape[1] >= 2:
        return pos[:, -1, :] + (pos[:, -1, :] - pos[:, -2, :])
    return pos[:, -1, :].copy()
