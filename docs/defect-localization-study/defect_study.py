"""Defect-localization study: can 32 sparse readings find a small heat source?

Uses the heat-source model in physai.defect.

  python defect_study.py predict   -> predictions.json (designs, Cramer-Rao bounds; before any fit)
  python defect_study.py run OUT   -> runs.csv + metadata.json (paired by seed)
"""

import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from math import erf, sqrt
from pathlib import Path

import numpy as np

from physai.defect import Source, crb, fit_defect, series
from physai.experiments import _init_worker
from physai.heat import Problem
from physai.windows import code_sha

HERE = Path(__file__).parent
P, S = Problem(), Source()
SETTINGS = dict(
    source=dict(q=S.q, width=S.width, x0_bounds=S.x0_bounds), alpha_bounds=P.alpha_bounds,
    n_obs=32, alphas=(0.6, 1.2), x0s=(0.3, 0.55, 0.75), noise_levels=(0.01, 0.03), seeds=tuple(range(7400, 7420)),
    found_threshold=0.05, estimator="FTCS nx=64 with source; 8 x 17 scan of (log alpha, x0), best 3 refined by bounded least squares",
    rng="numpy PCG64 per seed: x ~ U(0.02, 0.98), t ~ U(0.004, 0.196), z ~ N(0, 1), 32 each, in order",
    pairing="all designs of a seed share z; the scattered design uses that seed's x, t",
)
DESIGNS = {
    "four_sensors": np.meshgrid([0.2, 0.4, 0.6, 0.8], np.linspace(0.025, 0.2, 8)),
    "two_sensors": np.meshgrid([1 / 3, 2 / 3], np.linspace(0.0125, 0.2, 16)),
}
DESIGNS = {k: (x.ravel(), t.ravel()) for k, (x, t) in DESIGNS.items()}
NAMES = ("scattered", "four_sensors", "two_sensors")


def draws(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    return rng.uniform(0.02, 0.98, 32), rng.uniform(0.004, 0.196, 32), rng.standard_normal(32)


def readings(design, seed):
    xr, tr, z = draws(seed)
    x, t = (xr, tr) if design == "scattered" else DESIGNS[design]
    return x, t, z


def protocol_sha():
    body = dict(settings=SETTINGS, designs={k: [a.tolist() for a in v] for k, v in DESIGNS.items()})
    return sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def p_found(sd):
    return erf(SETTINGS["found_threshold"] / (sd * sqrt(2)))


def fit(job):
    design, alpha, x0, seed, sigma = job
    x, t, z = readings(design, seed)
    row = dict(run_id=f"{design}-a{alpha}-x{x0}-s{seed}-sd{sigma}", design=design, alpha_true=alpha, x0_true=x0,
               seed=seed, noise=sigma)
    try:
        t0 = time.perf_counter()
        a, s, n = fit_defect(P, S, (x, t, series(x, t, alpha, x0, P, S) + sigma * z))
        err = abs(s - x0)
        near = min(abs(a - P.alpha_bounds[0]), abs(a - P.alpha_bounds[1]), abs(s - S.x0_bounds[0]), abs(s - S.x0_bounds[1])) <= 1e-3
        return dict(row, alpha_hat=a, x0_hat=s, x0_abs_err=err, alpha_rel_err=abs(a - alpha) / alpha,
                    found=err <= SETTINGS["found_threshold"], n_solves=n, runtime_s=time.perf_counter() - t0,
                    crb_x0=crb(x, t, alpha, x0, P, S, sigma)[1], status="ok" if np.isfinite([a, s]).all() else "flagged",
                    reason="", near_bound=near)
    except Exception as exc:
        return dict(row, status="error", reason=repr(exc)[:200])


def main():
    if sys.argv[1] == "predict":
        preds = []
        for d in NAMES:
            for a in SETTINGS["alphas"]:
                for x0 in SETTINGS["x0s"]:
                    for sg in SETTINGS["noise_levels"]:
                        sds = [crb(*readings(d, s)[:2], a, x0, P, S, sg) for s in SETTINGS["seeds"]]
                        ca, cx = np.median([v[0] for v in sds]), np.median([v[1] for v in sds])
                        preds.append(dict(design=d, alpha=a, x0=x0, sigma=sg, crb_x0=float(cx), crb_alpha_rel=float(ca / a),
                                          p_success=float(np.mean([p_found(v[1]) for v in sds]))))
        (HERE / "predictions.json").write_text(json.dumps(dict(
            protocol_sha256=protocol_sha(), settings=SETTINGS,
            designs={k: [a.tolist() for a in v] for k, v in DESIGNS.items()}, predictions=preds), indent=1))
        print("protocol", protocol_sha())
        for p in preds:
            print(f"{p['design']:12} a={p['alpha']} x0={p['x0']:<4} sd={p['sigma']}  CRB x0 {p['crb_x0']:.4f}  "
                  f"alpha {p['crb_alpha_rel']*100:.2f}%  predicted found {p['p_success']*100:.0f}%")
        return
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    jobs = [(d, a, x0, s, sg) for d in NAMES for a in SETTINGS["alphas"] for x0 in SETTINGS["x0s"]
            for s in SETTINGS["seeds"] for sg in SETTINGS["noise_levels"]]
    t0 = time.perf_counter()
    with ProcessPoolExecutor(2, initializer=_init_worker) as pool:
        rows = list(pool.map(fit, jobs))
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with open(out / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    commit, tree = code_sha()
    (out / "metadata.json").write_text(json.dumps(dict(protocol_sha256=protocol_sha(), code_sha=commit, code_tree_sha=tree,
        n_jobs=len(jobs), statuses={k: sum(r["status"] == k for r in rows) for k in ("ok", "flagged", "error")},
        near_bound=sum(bool(r.get("near_bound")) for r in rows), wall_time_s=time.perf_counter() - t0), indent=1))
    print(len(rows), "fits", round(time.perf_counter() - t0, 1), "s")


if __name__ == "__main__":
    main()
