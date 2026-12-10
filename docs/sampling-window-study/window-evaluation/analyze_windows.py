"""Stage 5 paired analysis of window_runs.csv, as written in Staged-experimental-design.md.

e = |alpha_hat - alpha| / alpha, d = e_late - e_early (positive d favours early).
First valid ("ok") attempt per run; complete pairs within each stratum; 10,000 seed-block
bootstrap medians with PCG64 seed 9301; ties at |d| <= 1e-12. Primary sigma = 0.01.
Prepared before the evaluation results were seen.
"""
import csv
import sys
from collections import defaultdict

import numpy as np


def first_valid(rows):
    """Keep the first ok attempt per run_id; count runs with no valid attempt by window/reason."""
    best, failed = {}, defaultdict(int)
    for r in sorted(rows, key=lambda r: (r["run_id"], int(r["attempt"]))):
        if r["run_id"] in best:
            continue
        if r["status"] == "ok":
            best[r["run_id"]] = r
    for r in rows:
        if r["run_id"] not in best and int(r["attempt"]) == max(
                int(x["attempt"]) for x in rows if x["run_id"] == r["run_id"]):
            failed[(r["window"], r["status"], r["reason"])] += 1
    return list(best.values()), dict(failed)


def paired(valid, method, alpha, sigma):
    by = defaultdict(dict)
    for r in valid:
        if r["method"] == method and float(r["alpha_true"]) == alpha and float(r["noise"]) == sigma:
            by[int(r["seed"])][r["window"]] = float(r["alpha_rel_err"])
    seeds = sorted(s for s, w in by.items() if {"early", "late"} <= set(w))
    d = np.array([by[s]["late"] - by[s]["early"] for s in seeds])
    return seeds, d, len(by) - len(seeds)


def summarize(d, n_boot=10_000, seed=9301):
    rng = np.random.Generator(np.random.PCG64(seed))
    boot = np.median(d[rng.integers(0, len(d), (n_boot, len(d)))], axis=1)
    return dict(n=len(d), median=np.median(d), q1=np.quantile(d, 0.25), q3=np.quantile(d, 0.75),
                early=int((d > 1e-12).sum()), late=int((d < -1e-12).sum()),
                ties=int((np.abs(d) <= 1e-12).sum()),
                lo=np.quantile(boot, 0.025), hi=np.quantile(boot, 0.975))


def main(path):
    rows = list(csv.DictReader(open(path)))
    valid, failed = first_valid(rows)
    near = sum(r["near_bound"] == "True" for r in valid)
    print(f"{len(rows)} attempt rows, {len(valid)} valid runs; no valid fit: {failed or 'none'}; "
          f"near-bound diagnostics: {near}")
    for sigma in (0.01, 0.0, 0.03):
        label = "PRIMARY" if sigma == 0.01 else "exploratory"
        print(f"\nsigma = {sigma} ({label}); d = e_late - e_early in percentage points, positive favours early")
        for alpha in (0.65, 1.35):
            for method in ("FD", "PINN"):
                seeds, d, excluded = paired(valid, method, alpha, sigma)
                s = summarize(d)
                print(f"  alpha={alpha:<4} {method:4}  n={s['n']:2} (excluded {excluded})  "
                      f"median d={s['median']*100:+.3f}  IQR [{s['q1']*100:+.3f}, {s['q3']*100:+.3f}]  "
                      f"95% boot [{s['lo']*100:+.3f}, {s['hi']*100:+.3f}]  "
                      f"early/late/tie {s['early']}/{s['late']}/{s['ties']}")
        for alpha in (0.65, 1.35):  # method comparison within the same seeds
            sf, df, _ = paired(valid, "FD", alpha, sigma)
            sp, dp, _ = paired(valid, "PINN", alpha, sigma)
            common = sorted(set(sf) & set(sp))
            dd = np.array([dp[sp.index(s)] - df[sf.index(s)] for s in common])
            s = summarize(dd)
            print(f"  alpha={alpha:<4} d_PINN - d_FD  n={s['n']}  median {s['median']*100:+.3f}  "
                  f"95% boot [{s['lo']*100:+.3f}, {s['hi']*100:+.3f}]")
    print("\nMedian relative alpha error (%) and median fit seconds, sigma = 0.01")
    for alpha in (0.65, 1.35):
        for method in ("FD", "PINN"):
            for window in ("early", "late"):
                sel = [r for r in valid if r["method"] == method and float(r["alpha_true"]) == alpha
                       and float(r["noise"]) == 0.01 and r["window"] == window]
                e = np.median([float(r["alpha_rel_err"]) for r in sel]) * 100
                f = np.median([float(r["field_rel_l2"]) for r in sel]) * 100
                t = np.median([float(r["runtime_s"]) for r in sel])
                print(f"  alpha={alpha:<4} {method:4} {window:5}  alpha err {e:.3f}%  field err {f:.3f}%  fit {t:.2f} s")


if __name__ == "__main__":
    main(sys.argv[1])
