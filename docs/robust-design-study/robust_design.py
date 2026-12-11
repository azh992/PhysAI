"""Robust-design test: random, single-alpha optimal and prior-robust placements of 32 readings.

Uses the existing analytic solution, information module and fit-and-score routine.

  python robust_design.py design   -> designs.json + predicted bounds (before any fit)
  python robust_design.py run OUT  -> runs.csv + metadata.json (FTCS fits, paired by seed)
"""

import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from physai.experiments import PROTOCOLS, _init_worker, fit_and_score
from physai.heat import Problem, analytic
from physai.information import crb_sd, sensitivity
from physai.windows import code_sha

HERE = Path(__file__).parent
P, BASE = Problem(), PROTOCOLS["full"]
SETTINGS = dict(
    n_obs=32, t_range=(0.004, 0.196), x_range=(0.02, 0.98),
    candidates="x and t on 49 x 49 grids over the ranges above",
    alpha_prior=(0.1, 2.0), prior_grid=40, design_alpha=1.05,
    eval_alphas=(0.15, 0.6, 1.05, 1.8), seeds=tuple(range(7300, 7320)), noise_levels=(0.01, 0.03),
    eval_alpha_note="changed from (0.3, 1.05, 1.8) after computing bounds, before any fit, to include the "
                    "low-alpha region where the single-alpha design's bound is worst",
    method="FD", rng="numpy PCG64 per seed: x ~ U(x_range), t ~ U(t_range), z ~ N(0,1), in order",
    pairing="the same z (noise draws) for all three designs of a seed; random design uses that seed's x, t",
)


def candidates():
    x, t = np.meshgrid(np.linspace(*SETTINGS["x_range"], 49), np.linspace(*SETTINGS["t_range"], 49))
    return x.ravel(), t.ravel()


def rel_info(x, t, alpha):
    """Information per reading about log(alpha), sigma = 1: alpha^2 s^2."""
    return alpha**2 * sensitivity(x, t, alpha, P.coeffs) ** 2


def round_weights(w, n):
    """Largest-remainder rounding of continuous weights to n readings."""
    base = np.floor(w).astype(int)
    for j in np.argsort(-(w - base))[: n - base.sum()]:
        base[j] += 1
    return base


def make_designs():
    xc, tc = candidates()
    n = SETTINGS["n_obs"]
    j = np.argmax(rel_info(xc, tc, SETTINGS["design_alpha"]))
    single = (np.full(n, xc[j]), np.full(n, tc[j]))
    alphas = np.linspace(*SETTINGS["alpha_prior"], SETTINGS["prior_grid"])
    F = np.array([rel_info(xc, tc, a) for a in alphas])  # (alphas, candidates)
    m = len(xc)
    # maximise tau subject to F w >= tau, sum w = n, w >= 0  (variables: w..., tau)
    res = linprog(np.r_[np.zeros(m), -1.0], A_ub=np.c_[-F, np.ones(len(alphas))], b_ub=np.zeros(len(alphas)),
                  A_eq=np.r_[np.ones(m), 0.0][None], b_eq=[n], bounds=[(0, None)] * m + [(None, None)], method="highs")
    assert res.success, res.message
    k = round_weights(res.x[:m], n)
    robust = (np.repeat(xc, k), np.repeat(tc, k))
    return dict(single=[a.tolist() for a in single], robust=[a.tolist() for a in robust])


def observations(design, designs, alpha, seed, sigma):
    rng = np.random.Generator(np.random.PCG64(seed))
    n = SETTINGS["n_obs"]
    xr, tr, z = rng.uniform(*SETTINGS["x_range"], n), rng.uniform(*SETTINGS["t_range"], n), rng.standard_normal(n)
    x, t = (xr, tr) if design == "random" else map(np.asarray, designs[design])
    return x, t, analytic(x, t, alpha, P.coeffs) + sigma * z


def protocol():
    return dict(settings=SETTINGS, designs=json.loads((HERE / "designs.json").read_text())["designs"])


def protocol_sha():
    return sha256(json.dumps(protocol(), sort_keys=True).encode()).hexdigest()


def fit(job):
    design, alpha, seed, sigma = job
    designs = protocol()["designs"]
    data = observations(design, designs, alpha, seed, sigma)
    row = dict(run_id=f"{design}-a{alpha}-s{seed}-sd{sigma}", design=design, alpha_true=alpha, seed=seed, noise=sigma)
    try:
        r = fit_and_score(BASE, SETTINGS["method"], data, alpha, seed)
        lo, hi = P.alpha_bounds
        ok = np.isfinite(r["alpha_hat"])
        return dict(row, **r, bound_rel=crb_sd(data[0], data[1], alpha, P.coeffs, sigma) / alpha,
                    status="ok" if ok else "flagged",
                    near_bound=bool(min(abs(r["alpha_hat"] - lo), abs(r["alpha_hat"] - hi)) <= 1e-3))
    except Exception as exc:
        return dict(row, status="error", reason=repr(exc)[:200])


def main():
    if sys.argv[1] == "design":
        designs = make_designs()
        pred = {}
        for name in ("single", "robust"):
            x, t = map(np.asarray, designs[name])
            pred[name] = {str(a): crb_sd(x, t, a, P.coeffs, 0.01) / a for a in SETTINGS["eval_alphas"]}
        pred["random"] = {str(a): float(np.median([crb_sd(*observations("random", designs, a, s, 0.01)[:2], a, P.coeffs, 0.01) / a
                                                  for s in SETTINGS["seeds"]])) for a in SETTINGS["eval_alphas"]}
        prior = np.linspace(*SETTINGS["alpha_prior"], 200)
        worst = {n: float(max(crb_sd(*map(np.asarray, designs[n]), a, P.coeffs, 0.01) / a for a in prior)) for n in ("single", "robust")}
        (HERE / "designs.json").write_text(json.dumps(dict(designs=designs, predicted_rel_sd_bound_sigma001=pred,
                                                           worst_case_over_prior_sigma001=worst), indent=1))
        print("protocol sha256", protocol_sha()); print(json.dumps(pred, indent=1)); print("worst case over prior", worst)
        for n in ("single", "robust"):
            x, t = map(np.asarray, designs[n]); pts = sorted({(round(a, 3), round(b, 3)) for a, b in zip(x, t)})
            print(n, len(pts), "distinct points:", pts[:12], "..." if len(pts) > 12 else "")
        return
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    jobs = [(d, a, s, e) for d in ("random", "single", "robust") for a in SETTINGS["eval_alphas"]
            for s in SETTINGS["seeds"] for e in SETTINGS["noise_levels"]]
    t0 = time.perf_counter()
    with ProcessPoolExecutor(2, initializer=_init_worker) as pool:
        rows = list(pool.map(fit, jobs))
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with open(out / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    commit, tree = code_sha()
    (out / "metadata.json").write_text(json.dumps(dict(protocol_sha256=protocol_sha(), code_sha=commit, code_tree_sha=tree,
        n_jobs=len(jobs), statuses={s: sum(r["status"] == s for r in rows) for s in ("ok", "flagged", "error")},
        near_bound=sum(bool(r.get("near_bound")) for r in rows), wall_time_s=time.perf_counter() - t0), indent=1))
    print(len(rows), "fits", round(time.perf_counter() - t0, 1), "s")


if __name__ == "__main__":
    main()
