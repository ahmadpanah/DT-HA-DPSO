"""Scaled dot-product UAV self-attention (Eq. 25) and the counterfactual
teammate context used by the credit-assignment critic (Eq. 27).

Teammates' one-hot actions are embedded into the *value* projection, which is
what keeps the critic permutation invariant in U (the paper's central
difference from COMA's concatenated joint action).
"""

from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F


class UAVSelfAttention(nn.Module):
    def __init__(self, d_x: int, n_actions: int):
        super().__init__()
        self.d_x = d_x
        self.n_actions = n_actions
        self.wq = nn.Linear(d_x, d_x)
        self.wk = nn.Linear(d_x, d_x)
        # Eq. (25) projects the embedding alone; Eq. (27) additionally embeds
        # teammates' one-hot actions, so the two paths need distinct shapes.
        self.wv = nn.Linear(d_x, d_x)
        self.wv_action = nn.Linear(d_x + n_actions, d_x)
        self.scale = d_x ** -0.5

    def _values(self, x: torch.Tensor, actions: torch.Tensor | None) -> torch.Tensor:
        if actions is None:
            return self.wv(x)
        one_hot = F.one_hot(actions.long(), self.n_actions).to(x.dtype)
        return self.wv_action(torch.cat([x, one_hot], dim=-1))

    def forward(self, x: torch.Tensor, actions: torch.Tensor | None = None
                ) -> tuple[torch.Tensor, torch.Tensor]:
        """c_u = sum_j alpha_uj W_V x_j, Eq. (25).  x: [B,U,dx]."""
        q, k = self.wq(x), self.wk(x)
        logits = torch.matmul(q, k.transpose(-1, -2)) * self.scale
        alpha = logits.softmax(dim=-1)
        c = torch.matmul(alpha, self._values(x, actions))
        return c, alpha

    def counterfactual(self, x: torch.Tensor, actions: torch.Tensor
                       ) -> tuple[torch.Tensor, torch.Tensor]:
        """c_u(t, a_{-u}) = sum_{j != u} alpha_uj W_V [x_j; e(a_j)], Eq. (27)."""
        q, k = self.wq(x), self.wk(x)
        logits = torch.matmul(q, k.transpose(-1, -2)) * self.scale
        u = x.shape[1]
        eye = torch.eye(u, dtype=torch.bool, device=x.device)[None]
        logits = logits.masked_fill(eye, -1e9)
        alpha = logits.softmax(dim=-1)
        c = torch.matmul(alpha, self._values(x, actions))
        return c, alpha
