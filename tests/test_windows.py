import dataclasses

import numpy as np
import pytest

import physai.experiments as experiments
from physai.experiments import PROTOCOLS
from physai.heat import Problem, analytic
from physai.pinn import train_pinn
from physai.windows import WINDOW_PROTOCOLS, _run, window_fit, window_observations

P = Problem()


def test_draw_order_counts_and_time_ranges_follow_stage_3():
    data = window_observations(P, 0.5, 7100, 32, 0.01)
    rng = np.random.Generator(np.random.PCG64(7100))
    x, q, z = rng.uniform(0.02, 0.98, 32), rng.uniform(0.0, 1.0, 32), rng.standard_normal(32)
    (xe, te, ye), (xl, tl, yl) = data["early"], data["late"]
    assert len(xe) == len(xl) == 32
    np.testing.assert_array_equal(xe, x)
    np.testing.assert_array_equal(xl, x)
    np.testing.assert_allclose(te, 0.004 + 0.046 * q)
    np.testing.assert_allclose(tl, 0.150 + 0.046 * q)
    assert te.min() >= 0.004 and te.max() < 0.050 and tl.min() >= 0.150 and tl.max() < 0.196
    for t, y in ((te, ye), (tl, yl)):  # the same noise vector in both windows
        np.testing.assert_allclose((y - analytic(x, t, 0.5, P.coeffs)) / 0.01, z, atol=1e-9)


def test_observations_are_deterministic_and_exact_without_noise():
    a = window_observations(P, 1.35, 7201, 32, 0.03)
    b = window_observations(P, 1.35, 7201, 32, 0.03)
    for w in a:
        for u, v in zip(a[w], b[w]):
            np.testing.assert_array_equal(u, v)
    for x, t, y in window_observations(P, 0.65, 7200, 32, 0.0).values():
        np.testing.assert_array_equal(y, analytic(x, t, 0.65, P.coeffs))


@pytest.mark.parametrize("method", ["FD", "PINN"])
def test_estimators_get_the_window_data_and_never_the_truth(monkeypatch, method):
    seen = {}

    def fake_fd(problem, data, nx):
        seen.update(problem=problem, data=data)
        return 0.6, 1

    def fake_pinn(problem, cfg, iters, seed, *, data):
        seen.update(problem=problem, data=data, seed=seed)
        return (lambda x, t: np.zeros_like(x)), 0.6, 0.0, 0.0

    monkeypatch.setattr(experiments, "fd_inverse", fake_fd)
    monkeypatch.setattr(experiments, "train_pinn", fake_pinn)
    wp = WINDOW_PROTOCOLS["pilot"]
    row = window_fit(wp, method, 0.5, 7100, "late", 0.01)
    expected = window_observations(P, 0.5, 7100, 32, 0.01)["late"]
    assert seen["problem"] == P  # Problem has no true-alpha field (see test_inverse)
    for got, want in zip(seen["data"], expected):
        np.testing.assert_array_equal(got, want)
    if method == "PINN":
        assert seen["seed"] == 7100 + 10000
    assert row["alpha_rel_err"] == pytest.approx(abs(0.6 - 0.5) / 0.5)


def test_fixed_pinn_seed_gives_identical_initialisation_and_collocation_across_windows():
    frozen = dataclasses.replace(PROTOCOLS["full"].pinn, lr=0.0, lr_milestones=())
    data = window_observations(P, 0.5, 7100, 32, 0.01)
    xg, tg = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0.01, 0.2, 5))
    preds = [train_pinn(P, frozen, 1, 17100, data=data[w])[0](xg, tg) for w in ("early", "late")]
    np.testing.assert_array_equal(*preds)


def test_frozen_evaluation_matrix_and_pilot_scope():
    ev, pilot = WINDOW_PROTOCOLS["evaluation"], WINDOW_PROTOCOLS["pilot"]
    jobs = ev.jobs()
    assert len(jobs) == 480 and sum(j[1] == "PINN" for j in jobs) == 240
    assert ev.alphas == (0.65, 1.35) and ev.seeds == tuple(range(7200, 7220))
    assert pilot.alphas == (0.5,) and pilot.seeds == (7100, 7101)
    assert not set(pilot.seeds) & set(ev.seeds)  # development seeds never touch evaluation


def _stub_fd(monkeypatch, *results):
    calls = iter(results)

    def fake_fd(problem, data, nx):
        r = next(calls)
        if isinstance(r, Exception):
            raise r
        return r, 1

    monkeypatch.setattr(experiments, "fd_inverse", fake_fd)


def test_stage4_error_is_kept_and_retried_once_with_identical_inputs(monkeypatch):
    _stub_fd(monkeypatch, RuntimeError("worker lost"), 0.66)
    job = (WINDOW_PROTOCOLS["evaluation"], "FD", 0.65, 7200, "early", 0.01)
    first, second = _run(job)
    assert first["run_id"] == second["run_id"] == "FD-a0.65-s7200-early-sd0.01"
    assert (first["attempt"], first["status"]) == (1, "error") and "worker lost" in first["reason"]
    assert (second["attempt"], second["status"], second["near_bound"]) == (2, "ok", False)
    assert second["n_obs"] == 32 and second["pinn_seed"] == ""


def test_stage4_flags_nonfinite_and_marks_near_bound(monkeypatch):
    _stub_fd(monkeypatch, float("nan"), 1.9995)
    job = (WINDOW_PROTOCOLS["evaluation"], "FD", 1.35, 7201, "late", 0.03)
    [nan_row] = _run(job)
    assert (nan_row["status"], nan_row["reason"]) == ("flagged", "nonfinite output")
    [edge_row] = _run(job)
    assert edge_row["status"] == "ok" and edge_row["near_bound"] is True  # diagnostic only


def test_benchmark_protocol_hash_unchanged_by_refactor():
    assert PROTOCOLS["full"].sha256() == "159705147e3bafb8c830ad39c0566c79f103eb2a595f60c6986a459b8ac49d27"
