"""Plot absolute diffusivity sensitivity over position and time."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from physai.heat import Problem
from physai.information import sensitivity

P = Problem()
t = np.linspace(0, P.t_final, 401); x = np.linspace(0, 1, 201)
T, X = np.meshgrid(t, x)
alphas = (0.65, 1.35)
S = [np.abs(sensitivity(X, T, a, P.coeffs)) for a in alphas]
vmax = max(s.max() for s in S)
ink, quiet = "#1f2328", "#59636e"

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True, constrained_layout=True)
for ax, a, s in zip(axes, alphas, S):
    im = ax.pcolormesh(T, X, s, cmap="Blues", vmin=0, vmax=vmax, shading="auto", rasterized=True)
    for name, t0 in (("early", 0.004), ("late", 0.150)):
        ax.add_patch(Rectangle((t0, 0.02), 0.046, 0.96, fill=False, ec=ink, lw=1.5, ls="-"))
        ax.text(t0 + 0.023, 1.005, f"{name} window", ha="center", va="bottom", fontsize=9, color=ink)
    tp = 1 / (a * np.pi**2)
    ax.axvline(tp, color="#c2410c", lw=1.5, ls="--")
    left = tp > 0.12
    ax.text(0.146 if left else tp + 0.003, 0.06, f"mode-1 peak\nt = 1/(απ²) = {tp:.3f}", fontsize=8.5, color=ink,
            ha="right" if left else "left",
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))
    ax.set_title(f"α = {a}   (max |s| = {s.max():.2f})", fontsize=11, color=ink, pad=16)
    ax.set_xlabel("time t", color=quiet); ax.set_xlim(0, P.t_final); ax.set_ylim(0, 1)
    ax.tick_params(colors=quiet, labelsize=9)
    for sp in ax.spines.values(): sp.set_color("#d0d7de")
axes[0].set_ylabel("position on the rod x", color=quiet)
cb = fig.colorbar(im, ax=axes, shrink=0.9, pad=0.02)
cb.set_label("|∂u/∂α|: how much one reading responds to α", color=quiet, fontsize=9)
cb.ax.tick_params(colors=quiet, labelsize=8)
fig.suptitle("Sensitivity of a temperature reading to the diffusivity α, by position and time",
             fontsize=12.5, color=ink)
fig.text(0.01, -0.03, "Analytic solution, coefficients (1, 0.5, 0.25). Both panels share a colour scale.", fontsize=8, color=quiet)
from pathlib import Path

out = Path(sys.argv[1])
if out.suffix.lower() != ".png":
    raise SystemExit("Provide a .png output path.")
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, dpi=200, bbox_inches="tight"); fig.savefig(out.with_suffix(".pdf"), bbox_inches="tight")
print("saved", out)
