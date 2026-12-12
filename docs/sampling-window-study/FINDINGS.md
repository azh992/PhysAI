# Step 8 · Findings

## What was tested

The frozen synthetic heat-equation study compared early and late windows with 32 matched readings, using an explicit finite-difference solver (FTCS) and a physics-informed neural network (PINN). The primary noise standard deviation was 0.01. Each diffusivity had 20 paired seeds. The complete matrix contained 480 fits across methods, noise levels, windows and diffusivities.

## Analytical derivation

The temperature mode for index k is proportional to exp(−α λₖ t), where λₖ = (kπ)². Differentiation with respect to α gives the sensitivity term −bₖ λₖ t exp(−α λₖ t) sin(kπx). Maximizing the time factor t exp(−α λₖ t) gives the mode-specific peak t = 1/(α λₖ). For independent Gaussian noise of variance σ², the likelihood score is the sum of residuals times sensitivity divided by σ². Taking its variance yields Fisher information Σsᵢ²/σ². The relative standard-deviation lower bound for an unbiased estimator is σ/(α√Σsᵢ²). The paired designs predict a lower bound late at α = 0.65 and early at α = 1.35.

## Findings

At α = 1.35, the median FTCS late-minus-early relative-error difference was +0.437 percentage points (95% seed-bootstrap interval +0.047 to +0.979). Early won in 14 of 20 pairs. At α = 0.65, the difference was −0.086 points (−0.462 to +0.258), which leaves the ranking unresolved. Across the primary conditions, the reported FTCS spread was 1.2–1.5 times the theoretical bound. The bound describes dispersion under a model and does not predict every paired win.

At α = 1.35 the median PINN estimates were 1.088 early and 1.015 late. Analytic least squares on the same readings recovered 1.349 and 1.344. Checkpoint controls showed movement after warm-up. Increasing observation weight could improve temperature fit while worsening diffusivity recovery because the observations affect α through the learned field and the PDE residual. No single dominant training factor was established.

## Scope

These are descriptive comparisons from one synthetic model, fixed settings, and 20 paired seeds per primary condition. Evidence about timing in this model does not validate an accelerator application. A separate experiment could vary the physics collocation design while holding the paired observations, seeds, training budget and model architecture fixed. Compare diffusivity bias, observation error and residuals on an independent grid.

## Evidence

- [Step 3 derivation and predictions](Step3-worksheet.md)
- [Frozen evaluation](Step7-evaluation-results.md) and [paired analysis output](window-evaluation/stage5_summary.txt)
- [Post-evaluation PINN diagnostic](PINN-diffusivity-diagnostic.md)

The records support project-level claims. Personal replication, derivation and interpretation should be credited only when independently documented.

## Real-data companion studies

- [CERN CMS dimuon selection](../cern-dimuon-study/README.md) asks how a tighter momentum selection changes a reconstructed mass distribution. The cut retained 6,397 of 10,000 events. In the fixed 80–100 GeV region, the median rose by 0.138 GeV and the interquartile range narrowed by 0.188 GeV.
- [Jefferson Lab CLAS angular coverage](../jlab-clas-study/README.md) asks what happens when a fit sees only forward angles. At one backward angle, the published cross section was 0.553 μb. The all-angle fit gave 0.561 μb, while forward-only extrapolation gave an unphysical −0.207 μb and about 11 times the statistical fit uncertainty.

The three studies examine timing, event selection, and angular coverage. The companion studies use published data and have their own protocols and scope. Alexander’s documented independent contribution is his reproduction of the 480-fit heat-equation evaluation.
