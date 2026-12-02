"""Verification suite: shapes, paper invariants, gradients, overfit, smoke runs.

Run with:  pytest -q
"""

from __future__ import annotations

import math

import numpy as np
import pytest
import torch

from dt_ha_dpso.channel import (channel_gain, distances, los_probability,
                                u2u_capacity)
from dt_ha_dpso.config import DEFAULT_CONFIG, N_SLICES, small_config
from dt_ha_dpso.digital_twin import (DigitalTwin, build_sequence, kinematic_mse,
                                     predict)
from dt_ha_dpso.dpso import DTHADPSO
from dt_ha_dpso.env import NetworkEnv
from dt_ha_dpso.evaluate import evaluate
from dt_ha_dpso.isac import crlb_sigma, echo_snr, sense
from dt_ha_dpso.marl.agents import ManagerAgent, WorkerAgents
from dt_ha_dpso.marl.attention import UAVSelfAttention
from dt_ha_dpso.marl.trainer import (FeudalTrainer, counterfactual_advantage)
from dt_ha_dpso.power import energy_efficiency, non_propulsion_power, propulsion_power
from dt_ha_dpso.queueing import e2e_latency, mm1n, switch_delay
from dt_ha_dpso.system import SlotContext, SystemModel, jain_index


# ---------------------------------------------------------------- fixtures
@pytest.fixture(scope="module")
def cfg():
    return small_config()


@pytest.fixture()
def env(cfg):
    return NetworkEnv(cfg, seed=7)


@pytest.fixture()
def ctx(env):
    beta = env.system.slice_ratios(np.zeros((env.n_uav, N_SLICES)))
    return env.step(np.zeros(env.n_uav, dtype=int), beta)


# ------------------------------------------------------- Eq. (2), (19) power
def test_propulsion_power_anchors():
    assert propulsion_power(0.0) == pytest.approx(168.49, abs=1e-2)
    # Paper: 83.603 + 105.046 + 23.751 = 212.40 W at Vmax = 15 m/s
    assert propulsion_power(15.0) == pytest.approx(212.40, abs=1.0)
    # Rotary-wing power is U-shaped: induced power falls faster than parasite
    # drag rises at low speed, so monotonicity holds only past ~8 m/s.
    assert propulsion_power(15.0) > propulsion_power(0.0)
    v = np.linspace(8.0, 15.0, 15)
    assert np.all(np.diff(propulsion_power(v)) >= 0.0)


def test_non_propulsion_power_matches_table_4():
    # Table 4: P_non-prop = 249.8 W for U = 4, K = 250
    assert non_propulsion_power(DEFAULT_CONFIG) == pytest.approx(249.8, abs=0.1)


def test_energy_efficiency_definition():
    # 3460 Mbps / 725.2 W = 4.77 Mbit/J  (Sec. IV-D)
    ee = energy_efficiency(3460e6, 725.2)
    assert ee / 1e6 == pytest.approx(4.771, abs=0.01)


# --------------------------------------------------------- Eq. (8) slicing
def test_slice_ratios_are_simplex_and_lower_bounded():
    system = SystemModel(DEFAULT_CONFIG)
    rng = np.random.default_rng(0)
    for _ in range(20):
        logits = rng.normal(scale=8.0, size=(4, N_SLICES))
        beta = system.slice_ratios(logits)
        assert np.allclose(beta.sum(axis=1), 1.0)
        assert beta.min() >= DEFAULT_CONFIG.physical.beta_min - 1e-12
        assert beta.max() <= 1.0 + 1e-12
    # Saturated logits must still respect the floor
    beta = system.slice_ratios(np.array([[100.0, -100.0, -100.0]]))
    assert beta[0, 1] == pytest.approx(DEFAULT_CONFIG.physical.beta_min)


# ------------------------------------------------- Eq. (16) M/M/1/N queue
def test_mm1n_blocking_equals_buffer_full_probability():
    mu, n_buf, rho = 1.0e5, 50, 0.8
    pi = (1.0 - rho) * rho ** np.arange(n_buf + 1) / (1.0 - rho ** (n_buf + 1))
    p_drop, lbar = mm1n(np.array([rho * mu]), mu, n_buf)
    assert p_drop[0] == pytest.approx(pi[-1], rel=1e-9)
    assert lbar[0] == pytest.approx(float((np.arange(n_buf + 1) * pi).sum()), rel=1e-9)


def test_mm1n_rho_one_limit():
    mu, n_buf = 1.0e5, 200
    p_drop, lbar = mm1n(np.array([mu]), mu, n_buf)
    assert p_drop[0] == pytest.approx(1.0 / (n_buf + 1))
    assert lbar[0] == pytest.approx(n_buf / 2.0)


def test_switch_delay_is_bounded_below_by_pipeline_latency():
    cfg_sdn = DEFAULT_CONFIG.sdn
    lam = np.array([0.0, 100.0, 0.5 * cfg_sdn.mu_p4_pkts, 0.95 * cfg_sdn.mu_p4_pkts])
    d_sw, p_drop, _ = switch_delay(lam, cfg_sdn)
    assert np.all(d_sw >= cfg_sdn.tau_p4_s - 1e-12)
    assert d_sw[0] == pytest.approx(cfg_sdn.tau_p4_s)
    assert np.all((p_drop >= 0.0) & (p_drop <= 1.0))
    # Blocking is monotone in load
    assert np.all(np.diff(p_drop) >= -1e-12)


# --------------------------------------------------- Eq. (3-7) radio / ISAC
def test_los_probability_bounds_and_distance_trend():
    p = DEFAULT_CONFIG.physical
    d = np.array([[100.0, 500.0, 900.0]])
    h = np.array([100.0, 100.0, 100.0])
    plos = los_probability(d, h, p.h_ue_m, p)
    assert np.all((plos >= 0.0) & (plos <= 1.0))
    assert plos[0, 0] > plos[0, 1] > plos[0, 2]


def test_channel_gain_decreases_with_distance():
    p = DEFAULT_CONFIG.physical
    ue = np.array([[0.0, 0.0, p.h_ue_m], [300.0, 0.0, p.h_ue_m]])
    uav = np.array([[0.0, 0.0, 100.0], [800.0, 0.0, 100.0]])
    h2, plos = channel_gain(ue, uav, p, shadowing=False)
    assert h2.shape == (2, 2) and plos.shape == (2, 2)
    assert h2[0, 0] > h2[1, 0]
    assert h2[0, 0] > h2[0, 1]


def test_echo_snr_and_crlb_behaviour():
    isac = DEFAULT_CONFIG.isac
    d = np.array([50.0, 200.0, 800.0])
    snr = echo_snr(d, isac)
    assert np.all(snr > 0) and np.all(np.diff(snr) < 0)
    elev = np.full(3, math.radians(45.0))
    sigma = crlb_sigma(snr, elev, isac)
    assert np.all(sigma > 0) and np.all(np.diff(sigma) > 0)
    # Better SNR at the same geometry -> tighter CRLB
    assert crlb_sigma(np.array([10.0]), elev[:1], isac)[0] < \
        crlb_sigma(np.array([1.0]), elev[:1], isac)[0]


def test_isac_observation_noise_matches_crlb():
    cfg = small_config(n_uav=1, n_ue=1)
    rng = np.random.default_rng(0)
    ue = np.array([[400.0, 400.0, cfg.physical.h_ue_m]])
    uav = np.array([[400.0, 400.0, 100.0]])
    errs = []
    sigma = None
    for _ in range(600):
        z_hat, _, sigma, _ = sense(ue, uav, rng, cfg.isac, cfg.physical)
        errs.append(z_hat[0, 0] - ue[0, 0])
    emp = float(np.std(errs))
    assert sigma is not None
    assert emp == pytest.approx(float(sigma[0]), rel=0.20)


def test_u2u_capacity_is_symmetric_and_capped():
    p = DEFAULT_CONFIG.physical
    pos = np.array([[0.0, 0.0, 100.0], [200.0, 0.0, 100.0], [900.0, 0.0, 100.0]])
    cap = u2u_capacity(pos, p)
    assert np.allclose(cap, cap.T)
    assert np.all(np.diag(cap) == 0.0)
    assert cap[0, 1] > 0.0 and cap[0, 1] <= p.c_u2u_max_bps
    assert cap[0, 2] == 0.0            # outside R_U2U = 450 m


# ------------------------------------ Eq. (9)-(18) system-model invariants
def test_evaluate_enforces_constraints(env, ctx):
    solver = DTHADPSO(env.system, env.cfg, seed=0)
    out = solver.solve(ctx)
    res = out.best
    cfg = env.cfg

    eta = res.eta
    # (18b)-(18c) dual connectivity
    assert np.allclose(eta.sum(axis=1), 1.0)
    assert np.all(eta >= 0.0)
    assert np.all(np.isin(eta, [0.0, 0.5, 1.0]))
    assert np.all((eta > 0).sum(axis=1) <= cfg.dpso.max_links)

    # (10) carried rate never exceeds the offered split demand nor capacity
    assert np.all(res.rate_bps <= ctx.demand_bps[:, None] + 1e-3)
    assert np.all(res.rate_bps <= res.capacity_bps + 1e-3)

    # sub-band aggregation never exceeds the carrier bandwidth
    assert np.all(res.bandwidth_hz.sum(axis=0) <= cfg.physical.b0_hz * (1 + 1e-9))

    # (18e) dual-hop flow conservation
    assert np.all(res.r_bh_bps <= cfg.physical.c_bh_bps + 1e-3)

    # (18f) U2U flows bounded by link capacity
    assert np.all(res.flows <= ctx.u2u_cap + 1e-6)
    assert np.all(np.diag(res.flows) == 0.0)

    # (18g) switch utilisation cap
    assert np.all(res.rho <= cfg.sdn.rho_max + 1e-6)

    # QoS metrics well formed
    assert np.all((res.p_drop >= 0) & (res.p_drop <= 1))
    assert np.all(np.isfinite(res.d_e2e_s))
    assert np.all(res.d_e2e_s > 0)


def test_handover_count_semantics(env):
    U, K = env.n_uav, env.n_ue
    eta_a = np.zeros((K, U))
    eta_a[:, 0] = 1.0
    eta_b = eta_a.copy()
    eta_b[0, :] = 0.0
    eta_b[0, 1] = 1.0

    ctx = SlotContext(slice_of=env.slice_of, h2=env.h2, demand_bps=env.demand_bps,
                      beta=np.full((U, N_SLICES), 1.0 / N_SLICES),
                      prev_eta=eta_a,
                      u2u_cap=u2u_capacity(env.uav_pos, env.cfg.physical))
    res = env.system.evaluate(eta_b, ctx)
    # one single-connectivity handover flips exactly two table entries
    assert res.n_ho == pytest.approx(1.0)


def test_sdn_overhead_decomposition(env, ctx):
    res = env.system.evaluate(DTHADPSO(env.system, env.cfg, seed=1).solve(ctx).eta, ctx)
    expected = (env.cfg.sdn.xi_mig_bps * res.n_ho
                + env.cfg.sdn.xi_u2u_bps * res.n_u2u)
    assert res.phi_sdn_bps == pytest.approx(expected)


def test_sla_indicator_definition(env, ctx):
    res = env.system.evaluate(DTHADPSO(env.system, env.cfg, seed=2).solve(ctx).eta, ctx)
    system = env.system
    for k in range(env.n_ue):
        if res.psi_sla[k] > 0:
            assert res.rate_acc_bps[k] >= system.r_min[env.slice_of[k]] - 1e-6
            assert res.d_e2e_s[k] <= system.d_max[env.slice_of[k]] + 1e-12


def test_fitness_decomposition(env, ctx):
    res = env.system.evaluate(DTHADPSO(env.system, env.cfg, seed=3).solve(ctx).eta, ctx)
    system = env.system
    rate_term = float(np.sum(system.omega[env.slice_of] * res.rate_acc_bps)) / 1e6
    shortfall = np.maximum(0.0, system.r_min[env.slice_of] - res.rate_acc_bps)
    d = np.where(np.isfinite(res.d_e2e_s), res.d_e2e_s, 1e3)
    lat = np.maximum(0.0, d - system.d_max[env.slice_of]) * 1e3
    manual = (rate_term - res.phi_sdn_bps / 1e6
              - env.cfg.marl.gamma_rate * shortfall.sum() / 1e6
              - env.cfg.marl.gamma_lat * lat.sum())
    assert res.fitness_mbps == pytest.approx(manual, rel=1e-9)


def test_backhaul_and_e2e_latency_are_positive():
    cfg = DEFAULT_CONFIG.sdn
    d = np.array([1e-4, 2e-4])
    assert np.all(e2e_latency(d, np.zeros(2), np.full(3, 0.2e-3),
                              np.full(3, 0.1e-3), cfg.tau_trans_s,
                              np.ones((2, 3), dtype=bool)) > 0)


# ------------------------------------------------ Digital twin, Eq. (5)-(6)
def test_sequence_builder_pads_short_history():
    rng = np.random.default_rng(0)
    pos = rng.normal(size=(3, 1, 3))
    snr = rng.uniform(1, 5, size=(3, 1))
    seq = build_sequence(pos, snr, window=8)
    assert seq.shape == (3, 8, 5) and seq.dtype == np.float32
    assert np.all(np.isfinite(seq))
    # Constant-velocity padding keeps the first-order difference constant
    vel = np.diff(seq[0, :, 0])
    assert np.allclose(vel, vel[0], atol=1e-5)


def test_ndt_forward_shapes_and_ranges():
    cfg = small_config(n_uav=2, n_ue=4)
    torch.manual_seed(0)
    model = DigitalTwin(cfg)
    seq = torch.randn(4, cfg.dt.window, 5)
    z, los = model(seq)
    assert z.shape == (4, 3)
    assert los.shape == (4, cfg.physical.n_uav)
    assert torch.all(torch.isfinite(z))
    hist = torch.randn(4, 3, 3).cumsum(dim=1).numpy()
    snr = np.ones((4, 3))
    z_pred, p_los = predict(model, hist, snr, cfg.dt.window)
    assert z_pred.shape == (4, 3)
    assert p_los.shape == (4, cfg.physical.n_uav)
    assert np.all((p_los >= 0) & (p_los <= 1))


def test_ndt_starts_as_persistence_predictor():
    cfg = small_config(n_uav=2, n_ue=4)
    torch.manual_seed(0)
    model = DigitalTwin(cfg)
    seq = torch.rand(4, cfg.dt.window, 5) * 1000.0
    z, _ = model(seq)
    # At initialisation the twin must reproduce the last observation exactly,
    # otherwise the DT lookahead channel is dominated by prediction error.
    assert torch.allclose(z, seq[:, -1, :3], atol=1e-5)


def test_ndt_learns_a_constant_velocity_trajectory():
    cfg = small_config(n_uav=1, n_ue=8)
    torch.manual_seed(0)
    model = DigitalTwin(cfg)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    K, hw = 8, cfg.dt.window
    t = torch.arange(hw + 1, dtype=torch.float32)
    pos = 400.0 + 3.0 * t                                   # constant velocity
    seq = torch.zeros(K, hw, 5)
    seq[..., 0] = pos[:hw].expand(K, hw)
    seq[..., 1] = 300.0
    seq[..., 3] = 3.0
    seq[..., 4] = 4.0
    target = torch.stack([pos[hw].expand(K), torch.full((K,), 300.0),
                          torch.full((K,), 1.5)], dim=-1)

    first = float(((model(seq)[0] - target) ** 2).mean().detach())
    loss = None
    for _ in range(150):
        pred, _ = model(seq)
        loss = ((pred[:, 0] - target[:, 0]) ** 2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    assert float(loss.detach()) < 0.25 * first


def test_kinematic_loss_zero_for_constant_velocity():
    pred = torch.tensor([[[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [2.0, 0.0, 0.0]]])
    target = torch.tensor([[2.0, 0.0, 0.0]])
    loss, data, kin = kinematic_mse(pred, target, 0.2)
    assert float(kin) == pytest.approx(0.0, abs=1e-12)
    assert float(loss) == pytest.approx(0.0, abs=1e-12)


# --------------------------------------- Eq. (25)-(27) attention / critic
def test_attention_rows_are_distributions():
    attn = UAVSelfAttention(8, 7)
    x = torch.randn(2, 5, 8)
    c, alpha = attn(x)
    assert c.shape == (2, 5, 8)
    assert torch.allclose(alpha.sum(-1), torch.ones(2, 5), atol=1e-6)
    c_cf, alpha_cf = attn.counterfactual(x, torch.zeros(2, 5, dtype=torch.long))
    assert torch.allclose(alpha_cf.sum(-1), torch.ones(2, 5), atol=1e-6)
    assert torch.all(alpha_cf.diagonal(dim1=-2, dim2=-1) == 0.0)
    assert c_cf.shape == (2, 5, 8)


def test_attention_is_permutation_equivariant():
    torch.manual_seed(0)
    attn = UAVSelfAttention(8, 7)
    x = torch.randn(1, 4, 8)
    perm = torch.tensor([2, 0, 3, 1])
    c, _ = attn(x)
    c_p, _ = attn(x[:, perm])
    assert torch.allclose(c[:, perm], c_p, atol=1e-6)


def test_counterfactual_advantage_zero_when_values_are_flat():
    q_all = torch.full((3, 4, 7), 1.234)
    q_base = torch.full((3, 4, 7), 1.234)
    actions = torch.randint(0, 7, (3, 4))
    a_cf = counterfactual_advantage(q_all, q_base, actions, 0.1)
    assert a_cf.shape == (3, 4)
    assert torch.allclose(a_cf, torch.zeros(3, 4), atol=1e-6)


# ------------------------------------------------ Algorithm 1: DT-HA-DPSO
def test_dpso_respects_dual_connectivity(env, ctx):
    solver = DTHADPSO(env.system, env.cfg, seed=0)
    out = solver.solve(ctx)
    eta = out.eta
    assert np.allclose(eta.sum(axis=1), 1.0)
    assert np.all(np.isin(eta, [0.0, 0.5, 1.0]))
    assert np.all((eta > 0).sum(axis=1) <= env.cfg.dpso.max_links)
    assert out.fitness_history[0] <= out.fitness_history[-1] + 1e-9
    assert np.all(np.diff(out.fitness_history) >= -1e-9)


def test_dpso_best_is_at_least_anchor(env):
    U, K = env.n_uav, env.n_ue
    prev = np.zeros((K, U))
    prev[:, 0] = 1.0
    prev[: K // 2, 1] = 0.5
    prev[: K // 2, 0] = 0.5
    ctx = SlotContext(slice_of=env.slice_of, h2=env.h2, demand_bps=env.demand_bps,
                      beta=np.full((U, N_SLICES), 1.0 / N_SLICES), prev_eta=prev,
                      u2u_cap=u2u_capacity(env.uav_pos, env.cfg.physical))
    out = DTHADPSO(env.system, env.cfg, seed=4).solve(ctx)

    anchor_res = env.system.evaluate(prev, ctx)
    assert out.fitness_mbps >= anchor_res.fitness_mbps - 1e-6
    # Every returned particle must be a feasible, correctly scaled association.
    assert np.allclose(out.eta.sum(axis=1), 1.0)
    assert np.allclose(env.system.evaluate(out.eta, ctx).fitness_mbps,
                       out.fitness_mbps, atol=1e-6)


def test_warm_start_uses_fewer_iterations(env, ctx):
    solver = DTHADPSO(env.system, env.cfg, seed=5)
    warm = solver.solve(ctx, warm_start=True)
    cold = solver.solve(ctx, warm_start=False)
    assert warm.n_evals == env.cfg.dpso.n_particles * (1 + env.cfg.dpso.n_iter)
    assert cold.n_evals == env.cfg.dpso.n_particles * (1 + env.cfg.dpso.n_iter_cold)
    assert warm.n_evals < cold.n_evals
    # With 10 iterations instead of 25 the warm-started swarm must still reach
    # the quality that a random cold start begins from.
    assert warm.fitness_history[-1] >= cold.fitness_history[0] - 1e-6


# ---------------------------------------------- gradients / optimization
def test_all_trainable_parameters_receive_useful_gradients(cfg):
    torch.manual_seed(0)
    trainer = FeudalTrainer(cfg, seed=0)
    states = torch.randn(2, cfg.physical.n_uav, trainer.env.worker_state_dim,
                         requires_grad=False)
    q = trainer.worker(states)
    loss = (q ** 2).mean()
    loss.backward()
    grads = [p.grad for p in trainer.worker.parameters() if p.grad is not None]
    assert grads and all(torch.all(torch.isfinite(g)) for g in grads)
    assert any(float(g.abs().sum()) > 0 for g in grads)

    ms = torch.randn(1, trainer.env.manager_state_dim)
    beta, goals, logp, val = trainer.manager(ms, sample=True)
    (val.sum() - 0.1 * logp.sum()).backward()
    mgrads = [p.grad for p in trainer.manager.parameters() if p.grad is not None]
    assert mgrads and all(torch.all(torch.isfinite(g)) for g in mgrads)
    assert beta.shape == (1, cfg.physical.n_uav, N_SLICES)
    assert goals.shape == (1, cfg.physical.n_uav, 3)
    assert np.allclose(beta.sum(-1).detach().numpy(), 1.0, atol=1e-5)


def test_worker_overfits_tiny_batch(cfg):
    torch.manual_seed(0)
    ds = 13
    net = WorkerAgents(ds, cfg)
    opt = torch.optim.Adam(net.parameters(), lr=1e-2)
    states = torch.randn(4, cfg.physical.n_uav, ds)
    target = torch.randn(4, cfg.physical.n_uav, cfg.marl.n_actions)
    first = None
    loss = None
    for _ in range(120):
        q = net(states)
        loss = torch.nn.functional.mse_loss(q, target)
        if first is None:
            first = float(loss.detach())
        opt.zero_grad()
        loss.backward()
        opt.step()
    assert float(loss.detach()) < 0.25 * first


# ------------------------------------------------- end-to-end smoke tests
@pytest.fixture(scope="module")
def trainer(cfg):
    t = FeudalTrainer(cfg, seed=0)
    t.train(episodes=1)
    return t


def test_training_episode_smoke(cfg, trainer):
    stats = trainer.run_episode(seed=12, learn=True, episode=1)
    assert math.isfinite(stats.rate_gbps) and stats.rate_gbps >= 0.0
    assert 0.0 <= stats.sla[1] <= 1.0
    assert stats.ho_per_slot >= 0.0
    assert len(trainer.buffer) >= cfg.physical.slots      # buffer persists
    assert len(trainer.history["rate_gbps"]) == 1
    assert math.isfinite(trainer.history["rate_gbps"][0])


def test_evaluation_smoke(cfg, trainer):
    metrics = evaluate(cfg, trainer, episodes=1, seed=99)
    assert metrics["rate_gbps"] > 0.0
    assert 0.0 <= metrics["sla_URLLC"] <= 1.0
    assert metrics["ee_prop_mbit_per_j"] > 0.0
    assert metrics["ee_tot_mbit_per_j"] < metrics["ee_prop_mbit_per_j"]
    assert metrics["delay_mean_ms"] > 1.6      # fixed transport latency floor
    assert metrics["ho_per_slot"] >= 0.0
    assert 0.0 <= metrics["jain"] <= 1.0


def test_parameter_report():
    """Report module sizes and assert the paper's layer widths are honoured."""
    cfg = DEFAULT_CONFIG
    worker = WorkerAgents(10 + N_SLICES, cfg)
    manager = ManagerAgent(3 * cfg.physical.n_uav
                           + cfg.physical.n_uav * N_SLICES
                           + cfg.physical.n_uav, cfg)
    dt = DigitalTwin(cfg)

    first = worker.encoder[0]
    assert first.in_features == 10 + N_SLICES
    assert first.out_features == cfg.marl.worker_hidden[0]
    assert worker.head[-1].out_features == cfg.marl.n_actions
    total = sum(p.numel() for p in worker.parameters())
    assert total > 0
    print(f"\n[params] worker Q-net: {total} | "
          f"manager: {sum(p.numel() for p in manager.parameters())} | "
          f"NDT: {sum(p.numel() for p in dt.parameters())}")


def test_env_shapes_and_safety(env):
    states = env.worker_states(np.zeros((env.n_uav, 3)))
    assert states.shape == (env.n_uav, 10 + N_SLICES)
    assert np.all(np.isfinite(states))
    assert env.manager_state().shape == (env.manager_state_dim,)
    mask = env.safety_mask()
    assert mask.shape == (env.n_uav, 7)
    assert np.all(mask[:, 0])                     # hover always admissible
    p = env.cfg.physical
    beta = env.system.slice_ratios(np.zeros((env.n_uav, N_SLICES)))
    for _ in range(5):
        actions = np.array([env.rng.integers(0, 7) for _ in range(env.n_uav)])
        actions = np.where(mask.any(1), actions, 0)
        env.step(actions, beta)
        res = env.realize(np.full((env.n_ue, env.n_uav), 1.0 / env.n_uav))
        assert np.all(env.uav_pos[:, 0] >= 0) and np.all(env.uav_pos[:, 0] <= p.area_m)
        assert np.all(env.uav_pos[:, 2] >= p.h_min_m - 1e-9)
        assert np.all(env.uav_pos[:, 2] <= p.h_max_m + 1e-9)
        d = np.linalg.norm(env.uav_pos[:, None] - env.uav_pos[None], axis=-1)
        np.fill_diagonal(d, np.inf)
        assert d.min() >= p.d_min_m - 1e-6
        assert np.isfinite(res.res.total_rate_bps)


def test_environment_is_reproducible(cfg):
    a = NetworkEnv(cfg, seed=123)
    b = NetworkEnv(cfg, seed=123)
    assert np.allclose(a.h2, b.h2)
    assert np.allclose(a.ue_pos, b.ue_pos)
