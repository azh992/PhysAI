"""How much a set of noisy readings can tell us about alpha.

For readings y_i = u(x_i, t_i; alpha) + sigma * z_i with independent z_i ~ N(0, 1), the Fisher
information is I(alpha) = sum_i s_i^2 / sigma^2 with s = du/dalpha, and the Cramer-Rao bound
sd(alpha_hat) >= 1 / sqrt(I) limits every unbiased estimator. No fits are run here.

"""

import numpy as np


def sensitivity(x, t, alpha, coeffs):
    """du/dalpha of heat.analytic: -sum_k b_k (k pi)^2 t exp(-alpha (k pi)^2 t) sin(k pi x)."""
    x, t = np.broadcast_arrays(np.asarray(x, float), np.asarray(t, float))
    return -sum(
        b * (k * np.pi) ** 2 * t * np.exp(-alpha * (k * np.pi) ** 2 * t) * np.sin(k * np.pi * x)
        for k, b in enumerate(coeffs, start=1)
    )


def fisher_information(x, t, alpha, coeffs, sigma):
    """I(alpha) for independent Gaussian noise of standard deviation sigma > 0."""
    if not np.isfinite(sigma) or sigma <= 0:
        raise ValueError("sigma must be finite and positive")
    return float(np.sum(sensitivity(x, t, alpha, coeffs) ** 2)) / sigma**2


def crb_sd(x, t, alpha, coeffs, sigma):
    """Cramer-Rao lower bound on the standard deviation of an unbiased alpha estimate."""
    information = fisher_information(x, t, alpha, coeffs, sigma)
    if information == 0:
        return float("inf")
    return 1.0 / np.sqrt(information)
