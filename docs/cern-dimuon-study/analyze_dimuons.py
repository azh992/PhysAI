"""Compare two transverse-momentum selections in CERN Open Data record 5208."""
import argparse
import hashlib
import json
from pathlib import Path
import zlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

MUON_MASS = 0.1056583755
DATA_CHECKSUM = 0x0D4CFE9F


def four_vector(pt, eta, phi):
    px = pt * np.cos(phi)
    py = pt * np.sin(phi)
    pz = pt * np.sinh(eta)
    energy = np.sqrt(px**2 + py**2 + pz**2 + MUON_MASS**2)
    return np.array([energy, px, py, pz])


def invariant_mass(first, second):
    total = first + second
    return np.sqrt(np.maximum(total[0] ** 2 - np.sum(total[1:] ** 2, axis=0), 0))


def location_width(masses):
    lower, middle, upper = np.percentile(masses, [25, 50, 75])
    return np.array([middle, upper - lower])


def analyze(csv_path, output):
    raw = csv_path.read_bytes()
    if zlib.adler32(raw) != DATA_CHECKSUM:
        raise ValueError("CSV checksum does not match CERN record 5208.")
    events = np.genfromtxt(csv_path, delimiter=",", names=True)
    if len(events) != 10_000:
        raise ValueError("Expected 10,000 events.")
    vectors = [
        four_vector(*(events[f"{field}{i}"] for field in ("pt", "eta", "phi")))
        for i in (1, 2)
    ]
    mass = invariant_mass(*vectors)
    if not np.all(np.isfinite(mass)):
        raise ValueError("Found non-finite reconstructed masses.")
    tight = (events["pt1"] > 30) & (events["pt2"] > 30)
    central = (mass >= 80) & (mass <= 100)
    baseline_central, tight_central = mass[central], mass[central & tight]
    baseline, selected = location_width(baseline_central), location_width(tight_central)
    rng = np.random.default_rng(5208)
    differences = []
    for _ in range(2000):
        sampled = rng.integers(len(events), size=len(events))
        m = mass[sampled]
        c = central[sampled]
        differences.append(location_width(m[c & tight[sampled]]) - location_width(m[c]))
    intervals = np.quantile(differences, [.025, .975], axis=0).T
    summary = {
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "baseline_events": len(events),
        "tight_events": int(tight.sum()),
        "baseline_core_events": len(baseline_central),
        "tight_core_events": len(tight_central),
        "metrics": ["median_GeV", "iqr_GeV"],
        "baseline": baseline.tolist(),
        "tight": selected.tolist(),
        "tight_minus_baseline": (selected - baseline).tolist(),
        "paired_bootstrap_95pct": intervals.tolist(),
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    fig, ax = plt.subplots(figsize=(8.4, 4.7), layout="constrained")
    bins = np.arange(60, 121, 1)
    for values, label, color, style in (
        (mass, f"Released sample (n = {len(mass):,})", "#195796", "-"),
        (mass[tight], f"Both muons above 30 GeV (n = {tight.sum():,})", "#b14d19", "--"),
    ):
        ax.hist(values, bins=bins, histtype="step", density=True, linewidth=2,
                label=label, color=color, linestyle=style)
    ax.set(title="CMS dimuon mass under two event selections",
           xlabel="Reconstructed dimuon mass (GeV)", ylabel="Normalized density (1/GeV)",
           xlim=(60, 120))
    ax.axvspan(80, 100, color="#888888", alpha=.09, label="Fixed summary region")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output / "dimuon-selection.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    analyze(args.csv, args.output)
