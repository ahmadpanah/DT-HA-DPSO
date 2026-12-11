"""Feudal agents (Sec. III-C).

* :class:`ManagerAgent`  - macro-timescale HAP policy: slice ratios (Eq. 8) and
  3D sub-goals g_u, plus a state value for the macro-advantage.
* :class:`WorkerAgents`  - shared (permutation-equivariant) UAV Q-network
  conditioned on the attention context c_u.
"""

from __future__ import annotations

import math

import torch
from torch import nn

from ..config import N_SLICES, Config
from .attention import UAVSelfAttention


def mlp(in_dim: int, hidden: tuple[int, ...], out_dim: int) -> nn.Sequential:
    layers: list[nn.Module] = []
    prev = in_dim
    for h in hidden:
        layers += [nn.Linear(prev, h), nn.ReLU()]
        prev = h
    layers.append(nn.Linear(prev, out_dim))
    return nn.Sequential(*layers)


def slice_ratios_torch(logits: torch.Tensor, beta_min: float) -> torch.Tensor:
    """Lower-bounded softmax, Eq. (8).  logits: [B,U,S] -> beta [B,U,S]."""
    soft = logits.softmax(dim=-1)
    return beta_min + (1.0 - N_SLICES * beta_min) * soft


class WorkerAgents(nn.Module):
    """Shared UAV worker network: encoder -> attention -> Q head."""

    def __init__(self, state_dim: int, cfg: Config, use_attention: bool = True):
        super().__init__()
        m = cfg.marl
        self.cfg = cfg
        # Ablation switch: without attention each agent's context is its own
        # embedding, i.e. a set of independent (single-agent) Q-networks.
        self.use_attention = use_attention
        self.encoder = mlp(state_dim, m.worker_hidden, m.d_x)
        self.attn = UAVSelfAttention(m.d_x, m.n_actions)
        self.head = mlp(2 * m.d_x, (128, 64), m.n_actions)

    def encode(self, states: torch.Tensor) -> torch.Tensor:
        return self.encoder(states)

    def q_from_context(self, x: torch.Tensor, c: torch.Tensor) -> torch.Tensor:
        return self.head(torch.cat([x, c], dim=-1))

    def forward(self, states: torch.Tensor) -> torch.Tensor:
        """Action-free Q values Q_u(s_u, c_u, .), shape [B,U,A]."""
        x = self.encode(states)
        c, _ = self.attn(x, None) if self.use_attention else (x, None)
        return self.q_from_context(x, c)

    def q_with_actions(self, states: torch.Tensor, actions: torch.Tensor,
                       counterfactual: bool = True
                       ) -> tuple[torch.Tensor, torch.Tensor]:
        """Q values under the teammate-action context of Eq. (27).

        Returns (q [B,U,A], c [B,U,dx]).
        """
        x = self.encode(states)
        if not self.use_attention:
            c = x
        elif counterfactual:
            c, _ = self.attn.counterfactual(x, actions)
        else:
            c, _ = self.attn(x, actions)
        return self.q_from_context(x, c), c


class ManagerAgent(nn.Module):
    """Macro HAP manager: stochastic slice logits + 3D sub-goals + value."""

    def __init__(self, state_dim: int, cfg: Config):
        super().__init__()
        self.cfg = cfg
        self.n_uav = cfg.physical.n_uav
        self.body = mlp(state_dim, cfg.marl.manager_hidden, 64)
        self.slice_head = nn.Linear(64, self.n_uav * N_SLICES)
        self.goal_head = nn.Linear(64, self.n_uav * 3)
        self.value_head = mlp(state_dim, cfg.marl.manager_hidden, 1)
        self.log_std = nn.Parameter(torch.full((self.n_uav * (N_SLICES + 3),), -1.5))

        # Start with near-uniform slice ratios and zero goals.
        nn.init.zeros_(self.slice_head.weight)
        nn.init.zeros_(self.slice_head.bias)
        nn.init.normal_(self.goal_head.weight, std=0.01)
        nn.init.zeros_(self.goal_head.bias)

    def forward(self, state: torch.Tensor, sample: bool = False
                ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        """Returns (beta [B,U,S], goals [B,U,3], logprob [B], value [B])."""
        h = self.body(state)
        s_mean = self.slice_head(h).view(-1, self.n_uav, N_SLICES)
        g_mean = torch.tanh(self.goal_head(h)).view(-1, self.n_uav, 3)
        mean = torch.cat([s_mean.flatten(1), g_mean.flatten(1)], dim=-1)
        std = self.log_std.exp().clamp_min(1e-3)
        batch = state.shape[0]
        val = self.value_head(state).squeeze(-1)

        if sample:
            eps = torch.randn_like(mean)
            z = mean + std * eps
            logprob = (-0.5 * ((z - mean) / std) ** 2
                       - torch.log(std) - 0.5 * math.log(2.0 * math.pi)).sum(-1)
        else:
            z = mean
            logprob = torch.zeros(batch, device=state.device)

        beta = slice_ratios_torch(z[:, :self.n_uav * N_SLICES]
                                  .view(-1, self.n_uav, N_SLICES),
                                  self.cfg.physical.beta_min)
        goals = z[:, self.n_uav * N_SLICES:].view(-1, self.n_uav, 3)
        return beta, goals, logprob, val
