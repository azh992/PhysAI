"""Compare full and forward-only angular coverage in CLAS measurement E16M25."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def design(x):
    return np.column_stack((np.ones_like(x), x, x**2))


def fit(x, y, sigma):
    weighted = design(x) / sigma[:, None]
    inverse = np.linalg.pinv(weighted)
    return inverse @ (y / sigma), inverse @ inverse.T


def predict(x, coefficients, covariance):
    matrix = design(x)
    return matrix @ coefficients, np.sqrt(np.einsum("ij,jk,ik->i", matrix, covariance, matrix))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.table.read_bytes()
    lines = raw.decode("ascii").splitlines()
    if lines[1] != "Measurement E16M25":
        raise ValueError("Expected CLAS measurement E16M25.")
    x, y, sigma = np.loadtxt(lines[8:]).T
    if np.any(sigma <= 0) or not np.all(np.isfinite([x, y, sigma])):
        raise ValueError("Invalid measurement or statistical error.")
    grid = np.linspace(x.min(), x.max(), 400)
    targets = np.array([-.5, 0, .5])
    forward = x >= 0
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    ax.errorbar(x, y, yerr=sigma, fmt="o", color="#252a32", capsize=2, label="CLAS statistical error")
    result = {"source_sha256": hashlib.sha256(raw).hexdigest(), "prediction_cos_theta": targets.tolist()}
    for label, mask, color, style in (
        ("All bins", np.ones_like(forward), "#195796", "-"),
        ("Forward bins", forward, "#b14d19", "--"),
    ):
        coefficients, covariance = fit(x[mask], y[mask], sigma[mask])
        mean, sd = predict(grid, coefficients, covariance)
        ax.plot(grid, mean, color=color, linestyle=style, label=label)
        ax.fill_between(grid, mean - 1.96*sd, mean + 1.96*sd, color=color, alpha=.12)
        mean, sd = predict(targets, coefficients, covariance)
        back = (design(x[~forward]) @ coefficients - y[~forward]) / sigma[~forward]
        result[label] = dict(n=int(mask.sum()), prediction=mean.tolist(), statistical_sd=sd.tolist(),
                             backward_standardized_rmse=float(np.sqrt(np.mean(back**2))))
    ax.axvline(0, color="#757575", linewidth=.8, linestyle=":")
    ax.set(title="CLAS kaon–Lambda photoproduction at W = 1.945 GeV",
           xlabel="Kaon angle cos(θ)", ylabel="Differential cross section (μb)")
    ax.legend(frameon=False)
    ax.text(.02,.02,"Shading: 95% statistical fit bands", transform=ax.transAxes, color="#454a50")
    args.output.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output / "angular-coverage.png", dpi=180)
    (args.output / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
