"""Optional integration with ns-3 / Mininet-WiFi / BMv2 profile outputs.

By default the pipeline uses the analytical values in ``config.py``.  When the
environment variable ``DT_SIM_INPUTS`` points at a directory containing
``channel_profile.json``, ``link_profile.json`` and/or ``p4_profile.json``
(see ``sim/README.md``), :func:`load_overrides` reads them and
:func:`apply_to_config` overrides the matching fields of a :class:`Config`.
"""

from __future__ import annotations

import json
import os
import pathlib
from dataclasses import replace

from .config import Config, PhysicalConfig, SDNConfig


def load_overrides(directory: str | os.PathLike | None = None) -> dict:
    d = pathlib.Path(directory or os.environ.get("DT_SIM_INPUTS", ""))
    if not d or not d.is_dir():
        return {}
    out: dict = {}
    for name in ("channel_profile.json", "link_profile.json",
                 "p4_profile.json"):
        p = d / name
        if p.exists():
            try:
                out[name] = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
    return out


def apply_to_config(cfg: Config, overrides: dict) -> Config:
    if not overrides:
        return cfg
    phys = cfg.physical
    sdn = cfg.sdn

    ch = overrides.get("channel_profile.json", {})
    if "shadowing_std_db_los" in ch:
        phys = replace(phys, chi_los_db=float(ch["shadowing_std_db_los"]))
    if "shadowing_std_db_nlos" in ch:
        phys = replace(phys, chi_nlos_db=float(ch["shadowing_std_db_nlos"]))

    link = overrides.get("link_profile.json", {})
    if "backhaul_capacity_bps" in link:
        phys = replace(phys, c_bh_bps=float(link["backhaul_capacity_bps"]))
    if "u2u_range_m" in link:
        phys = replace(phys, r_u2u_m=float(link["u2u_range_m"]))

    p4 = overrides.get("p4_profile.json", {})
    if "tau_p4_s" in p4:
        sdn = replace(sdn, tau_p4_s=float(p4["tau_p4_s"]))
    if "mu_p4_pkts" in p4:
        sdn = replace(sdn, mu_p4_pkts=float(p4["mu_p4_pkts"]))
    if "tau_sdn_s" in p4:
        sdn = replace(sdn, tau_sdn_s=float(p4["tau_sdn_s"]))

    return replace(cfg, physical=phys, sdn=sdn)
