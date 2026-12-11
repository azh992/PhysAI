import numpy as np
import pytest

from physai.defect import Source, crb, fisher, fit_defect, ftcs_source, profile, series
from physai.heat import Problem, analytic, interpolate

P, S = Problem(), Source()


def test_series_reduces_to_benchmark_without_source_and_at_t0():
    x = np.linspace(0, 1, 101)
    np.testing.assert_allclose(series(x, 0.13, 0.8, 0.4, P, Source(q=0.0)), analytic(x, 0.13, 0.8, P.coeffs), atol=1e-14)
    np.testing.assert_allclose(series(x, 0.0, 0.8, 0.4, P, S), analytic(x, 0.0, 0.8, P.coeffs), atol=1e-14)


def test_series_reaches_the_steady_state_of_the_forced_equation():
    xs = np.linspace(0, 1, 2001)
    u = series(xs, 50.0, 0.8, 0.4, P, S)
    lap = (u[2:] - 2 * u[1:-1] + u[:-2]) / (xs[1] - xs[0]) ** 2
    assert np.abs(0.8 * lap + S.q * profile(xs[1:-1], 0.4, S)).max() < 1e-3 * S.q


def test_ftcs_with_source_converges_to_the_series():
    xx, tt = np.meshgrid(np.linspace(0.02, 0.98, 25), np.linspace(0.01, 0.2, 10))
    truth = series(xx, tt, 1.2, 0.55, P, S)
    err = [np.abs(interpolate(*ftcs_source(1.2, 0.55, P, S, nx), xx, tt) - truth).max() for nx in (32, 64, 128)]
    assert err[0] > 2.5 * err[1] > 2.5 * 2.5 * err[2]  # roughly second order
    assert err[1] < 1e-3  # well below the noise levels studied


@pytest.mark.parametrize("alpha,x0", [(0.6, 0.75), (1.2, 0.3)])
def test_noise_free_data_recovers_alpha_and_position(alpha, x0):
    rng = np.random.default_rng(1)
    x, t = rng.uniform(0.02, 0.98, 32), rng.uniform(0.004, 0.196, 32)
    a, s, _ = fit_defect(P, S, (x, t, series(x, t, alpha, x0, P, S)))
    assert a == pytest.approx(alpha, rel=5e-3) and s == pytest.approx(x0, abs=5e-3)


def test_estimator_inputs_carry_no_truth_and_bounds_scale_with_noise():
    assert not {"x0", "alpha"} & (set(vars(S)) | set(vars(P)))
    x, t = np.linspace(0.1, 0.9, 32), np.linspace(0.02, 0.19, 32)
    F = fisher(x, t, 1.2, 0.3, P, S, 0.01)
    assert np.all(np.linalg.eigvalsh(F) > 0)
    b1, b3 = crb(x, t, 1.2, 0.3, P, S, 0.01), crb(x, t, 1.2, 0.3, P, S, 0.03)
    np.testing.assert_allclose(b3, 3 * np.asarray(b1), rtol=1e-9)
