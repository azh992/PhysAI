"""Heat equation with a small hidden heat source: u_t = alpha u_xx + q g(x; x0).

g(x; x0) = exp(-(x - x0)^2 / (2 w^2)) with known width w and strength q; alpha and the source
position x0 are unknown. Zero boundaries and the benchmark's sine-mode initial state as in heat.py.
The exact solution is the eigenfunction series
u = sum_k [b_k e^{-alpha lam_k t} + q c_k (1 - e^{-alpha lam_k t}) / (alpha lam_k)] sin(k pi x),
lam_k = (k pi)^2, c_k = 2 int_0^1 g sin(k pi x) dx. See docs/defect-localization-study.
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares

from .heat import Problem, initial, interpolate, stable_steps

N_MODES = 60  # c_k ~ exp(-(k pi w)^2 / 2) is below 1e-12 well before k = 60 for w = 0.04
_XQ = np.linspace(0.0, 1.0, 4001)


@dataclass(frozen=True)
class Source:
    """Known source shape and strength. Deliberately has no position field."""

    q: float = 5.0
    width: float = 0.04
    x0_bounds: tuple[float, float] = (0.1, 0.9)


def profile(x, x0, src: Source):
    return np.exp(-((np.asarray(x, float) - x0) ** 2) / (2 * src.width**2))


def _source_coeffs(x0, src):
    k = np.arange(1, N_MODES + 1)
    return 2 * np.trapezoid(profile(_XQ, x0, src) * np.sin(np.outer(k, np.pi * _XQ)), _XQ, axis=1)


def series(x, t, alpha, x0, problem: Problem, src: Source):
    """Exact solution (to series truncation) at scattered points."""
    x, t = np.broadcast_arrays(np.asarray(x, float), np.asarray(t, float))
    k = np.arange(1, N_MODES + 1)
    lam = (k * np.pi) ** 2
    b = np.zeros(N_MODES)
    b[: len(problem.coeffs)] = problem.coeffs
    decay = np.exp(-alpha * lam * t[..., None])
    amp = b * decay + src.q * _source_coeffs(x0, src) * (1 - decay) / (alpha * lam)
    return (amp * np.sin(k * np.pi * x[..., None])).sum(-1)


def ftcs_source(alpha, x0, problem: Problem, src: Source, nx=64, cfl=0.4):
    """FTCS with the source term; the step count is fixed by the upper alpha bound (as fd_field)."""
    nt = stable_steps(problem.alpha_bounds[1], problem.t_final, nx, cfl)
    dx, dt = 1.0 / nx, problem.t_final / nt
    r = alpha * dt / dx**2
    x = np.linspace(0.0, 1.0, nx + 1)
    forcing = dt * src.q * profile(x[1:-1], x0, src)
    U = np.empty((nt + 1, nx + 1))
    u = initial(x, problem.coeffs)
    u[0] = u[-1] = 0.0
    U[0] = u
    for n in range(1, nt + 1):
        u[1:-1] += r * (u[2:] - 2.0 * u[1:-1] + u[:-2]) + forcing
        U[n] = u
    return x, np.linspace(0.0, problem.t_final, nt + 1), U


def fit_defect(problem: Problem, src: Source, data, nx=64, n_alpha=8, n_x0=17, n_refine=3):
    """Bounded least squares for (alpha, x0) from data alone.

    A scan over a log-alpha by x0 grid guards against the local minima a position fit can
    have; the best n_refine scan points are refined with bounded least squares and the
    lowest-misfit result is returned. Returns (alpha_hat, x0_hat, n_forward_solves).
    """
    x, t, y = data
    calls = 0

    def resid(p):
        nonlocal calls
        calls += 1
        xg, tg, U = ftcs_source(p[0], p[1], problem, src, nx)
        return interpolate(xg, tg, U, x, t) - y

    (alo, ahi), (xlo, xhi) = problem.alpha_bounds, src.x0_bounds
    scan = [(np.mean(resid((a, s)) ** 2), a, s)
            for a in np.geomspace(alo, ahi, n_alpha) for s in np.linspace(xlo, xhi, n_x0)]
    best = None
    for _, a, s in sorted(scan)[:n_refine]:
        res = least_squares(resid, (a, s), bounds=((alo, xlo), (ahi, xhi)), x_scale=(1.0, 0.1))
        if best is None or res.cost < best.cost:
            best = res
    return float(best.x[0]), float(best.x[1]), calls


def fisher(x, t, alpha, x0, problem: Problem, src: Source, sigma, h=1e-5):
    """2 x 2 Fisher information for (alpha, x0) from central differences of the series."""
    J = np.stack([
        (series(x, t, alpha + h, x0, problem, src) - series(x, t, alpha - h, x0, problem, src)) / (2 * h),
        (series(x, t, alpha, x0 + h, problem, src) - series(x, t, alpha, x0 - h, problem, src)) / (2 * h),
    ], axis=-1)
    return J.T @ J / sigma**2


def crb(x, t, alpha, x0, problem: Problem, src: Source, sigma):
    """Cramer-Rao lower bounds on the standard deviations of alpha_hat and x0_hat."""
    return tuple(np.sqrt(np.diag(np.linalg.inv(fisher(x, t, alpha, x0, problem, src, sigma)))))
