"""Digital-Twin-warm-started, Handover-Aware DPSO with Feudal Counterfactual MARL.

Reproduction of Ahmadpanah & Montazerolghaem, "Autonomous 6G HAP-UAV-Ground
Integrated Networks: A Digital Twin-Driven Hierarchical SDN and Multi-Agent AI
Framework for Joint Slicing, Routing, and Trajectory Optimization",
IEEE Access, 2026.
"""

from .config import Config, SLICE_NAMES
from .system import SystemModel, SlotContext, SlotResult
from .digital_twin import DigitalTwin, build_sequence, kinematic_mse
from .dpso import DTHADPSO, DPSOResult
from .env import NetworkEnv, StepResult

__all__ = [
    "Config",
    "SLICE_NAMES",
    "SystemModel",
    "SlotContext",
    "SlotResult",
    "DigitalTwin",
    "build_sequence",
    "kinematic_mse",
    "DTHADPSO",
    "DPSOResult",
    "NetworkEnv",
    "StepResult",
]
