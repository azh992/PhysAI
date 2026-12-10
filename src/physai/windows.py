"""Early versus late sampling-window study (docs/sampling-window-study, Stages 1-3).

Reuses the benchmark's Problem, estimators and scoring through experiments.fit_and_score;
this module only builds the paired observations, the job matrix and the run record.
"""

import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import numpy as np

from .experiments import PROTOCOLS, TIMING_SCOPE, Protocol, _init_worker, cpu_model, fit_and_score, write_csv
from .heat import analytic

WINDOW_STARTS = {"early": 0.004, "late": 0.150}
WINDOW_WIDTH = 0.046
METHODS = ("PINN", "FD")
COLUMNS = ("run_id", "method", "alpha_true", "seed", "pinn_seed", "window", "noise", "n_obs",
           "alpha_hat", "alpha_abs_err", "alpha_rel_err", "field_rel_l2", "runtime_s", "cost",
           "cost_unit", "attempt", "status", "reason", "near_bound")


@dataclass(frozen=True)
class WindowProtocol:
    name: str
    alphas: tuple[float, ...]
    seeds: tuple[int, ...]
    noise_levels: tuple[float, ...] = (0.0, 0.01, 0.03)
    n_obs: int = 32
    pinn_seed_offset: int = 10000
    rng: str = "numpy PCG64; per seed draw x ~ U[0.02, 0.98], q ~ U[0, 1), z ~ N(0, 1) in order"
    base: Protocol = field(default_factory=lambda: PROTOCOLS["full"])  # solvers, PINN, eval grid

    def jobs(self):
        return [(self, m, a, s, w, e) for m in METHODS for a in self.alphas for s in self.seeds
                for w in WINDOW_STARTS for e in self.noise_levels]

    def to_json(self):
        return json.dumps(asdict(self), sort_keys=True, indent=2)

    def sha256(self):
        return sha256(self.to_json().encode()).hexdigest()


WINDOW_PROTOCOLS = {
    "pilot": WindowProtocol("pilot", alphas=(0.5,), seeds=(7100, 7101)),
    "evaluation": WindowProtocol("evaluation", alphas=(0.65, 1.35), seeds=tuple(range(7200, 7220))),
}


def window_observations(problem, alpha, seed, n, sigma):
    """Stage 3: the same x, q and z for both windows; only the times and clean signal shift."""
    rng = np.random.Generator(np.random.PCG64(seed))
    x, q, z = rng.uniform(0.02, 0.98, n), rng.uniform(0.0, 1.0, n), rng.standard_normal(n)
    data = {}
    for window, start in WINDOW_STARTS.items():
        t = start + WINDOW_WIDTH * q
        data[window] = (x, t, analytic(x, t, alpha, problem.coeffs) + sigma * z)
    return data


def window_fit(wp: WindowProtocol, method, alpha, seed, window, sigma):
    # Truth synthesises the data here and is used in fit_and_score for scoring only.
    data = window_observations(wp.base.problem, alpha, seed, wp.n_obs, sigma)[window]
    return dict(method=method, alpha_true=alpha, seed=seed, window=window, noise=sigma,
                **fit_and_score(wp.base, method, data, alpha, seed + wp.pinn_seed_offset))


def _run(job):
    """Stage 4: one row per attempt; an exception is retried once with identical inputs."""
    wp, method, alpha, seed, window, sigma = job
    ident = dict(run_id=f"{method}-a{alpha}-s{seed}-{window}-sd{sigma}", method=method,
                 alpha_true=alpha, seed=seed,
                 pinn_seed=seed + wp.pinn_seed_offset if method == "PINN" else "",
                 window=window, noise=sigma, n_obs=wp.n_obs)
    rows = []
    for attempt in (1, 2):
        try:
            fit = window_fit(*job)
        except Exception as exc:  # infrastructure or solver error: keep the row, retry once
            rows.append(dict(ident, attempt=attempt, status="error", reason=repr(exc)[:200]))
            continue
        metrics = [fit[k] for k in ("alpha_hat", "alpha_rel_err", "field_rel_l2", "runtime_s")]
        lo, hi = wp.base.problem.alpha_bounds
        near = min(abs(fit["alpha_hat"] - lo), abs(fit["alpha_hat"] - hi)) <= 1e-3
        status, reason = ("flagged", "nonfinite output") if not np.all(np.isfinite(metrics)) else ("ok", "")
        fit = {k: v for k, v in fit.items() if k not in ident and k != "seed"}
        rows.append(dict(ident, **fit, attempt=attempt, status=status, reason=reason, near_bound=near))
        break
    return rows


def code_sha():
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                             check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True, check=True).stdout.strip()
        tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], capture_output=True, text=True,
                              check=True).stdout.strip()
        return sha + ("-dirty" if dirty else ""), tree
    except (OSError, subprocess.SubprocessError):
        return "unknown", "unknown"


def run_windows(wp: WindowProtocol, out: Path, workers=None):
    out.mkdir(parents=True, exist_ok=True)
    workers = workers or min(8, os.cpu_count() or 1)
    started, t0 = datetime.now(timezone.utc), time.perf_counter()
    with ProcessPoolExecutor(workers, initializer=_init_worker) as pool:
        attempts = pool.map(_run, wp.jobs())  # map preserves job order -> stable CSV
        rows = [{c: r.get(c, "") for c in COLUMNS} for job_rows in attempts for r in job_rows]
    write_csv(out / "window_runs.csv", rows)
    (out / "protocol.json").write_text(wp.to_json())
    commit, tree = code_sha()
    statuses = [r["status"] for r in rows]
    meta = dict(
        protocol=wp.name, protocol_sha256=wp.sha256(), code_sha=commit, code_tree_sha=tree,
        n_jobs=len(wp.jobs()), n_ok=statuses.count("ok"), n_flagged=statuses.count("flagged"),
        n_error_attempts=statuses.count("error"),
        n_near_bound=sum(r["near_bound"] is True for r in rows),
        started_utc=started.isoformat(), wall_time_s=time.perf_counter() - t0, workers=workers,
        torch_threads_per_worker=1, n_rows=len(rows), python=sys.version.split()[0],
        platform=platform.platform(), cpu_model=cpu_model(), logical_cpus=os.cpu_count(),
        versions={k: version(k) for k in ("physai", "numpy", "scipy", "torch")},
        runtime_scope=TIMING_SCOPE,
    )
    (out / "metadata.json").write_text(json.dumps(meta, indent=2))
    return meta
