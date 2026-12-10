import numpy as np
import pytest

from physai.heat import Problem, analytic
from physai.information import crb_sd, fisher_information, sensitivity

P = Problem()


@pytest.mark.parametrize("alpha", [0.5, 0.65, 1.35])
def test_sensitivity_matches_finite_difference(alpha):
    rng = np.random.default_rng(0)
    x, t, h = rng.uniform(0, 1, 200), rng.uniform(0, P.t_final, 200), 1e-6
    fd = (analytic(x, t, alpha + h, P.coeffs) - analytic(x, t, alpha - h, P.coeffs)) / (2 * h)
    assert np.allclose(sensitivity(x, t, alpha, P.coeffs), fd, atol=1e-8)


def test_no_information_at_start_or_boundaries():
    assert np.allclose(sensitivity([0.3, 0.7], 0.0, 0.8, P.coeffs), 0.0)
    assert np.isinf(crb_sd([0.3, 0.7], 0.0, 0.8, P.coeffs, 0.01))
    assert np.allclose(sensitivity([0.0, 1.0], 0.1, 0.8, P.coeffs), 0.0, atol=1e-14)


def test_single_mode_sensitivity_peaks_at_one_over_alpha_k2pi2():
    alpha, t = 0.65, np.linspace(1e-4, 0.5, 50001)
    peak = t[np.argmax(np.abs(sensitivity(0.5, t, alpha, (1.0,))))]
    assert peak == pytest.approx(1 / (alpha * np.pi**2), abs=1e-4)


def test_bound_scales_with_noise_and_rejects_zero_noise():
    x, t = np.linspace(0.1, 0.9, 32), np.linspace(0.01, 0.19, 32)
    sd1, sd3 = (crb_sd(x, t, 0.5, P.coeffs, s) for s in (0.01, 0.03))
    assert sd3 == pytest.approx(3 * sd1)
    assert fisher_information(x, t, 0.5, P.coeffs, 0.01) == pytest.approx(sd1**-2)
    with pytest.raises(ValueError):
        fisher_information(x, t, 0.5, P.coeffs, 0.0)
