# Proposed Fisher-information analysis

This planning note supports the [paired sampling-window protocol](Staged-experimental-design.md). It describes proposed work and reports no evaluation results.

## The enrichment: the theoretical limit on α

Because the benchmark's solution is known in closed form, the best possible accuracy of any estimator can be computed before a single fit is run.

**Reframed question.** For a fixed budget of 32 readings, how much information about α does each time window carry, and how close do bounded FTCS least squares and the PINN come to that limit?

### Sensitivity

The solution is a sum of decaying sine modes with amplitudes b = (1, 0.5, 0.25). Differentiating with respect to α gives the sensitivity of one reading:

$$u(x,t;\alpha) = \sum_{k=1}^{3} b_k \, e^{-\alpha (k\pi)^2 t} \sin(k\pi x)$$

$$s(x,t;\alpha) = \frac{\partial u}{\partial \alpha} = -\sum_{k=1}^{3} b_k \,(k\pi)^2\, t\, e^{-\alpha (k\pi)^2 t} \sin(k\pi x)$$

Each mode's term is zero at t = 0, peaks at t = 1/(α(kπ)²) and then decays. Higher modes peak earlier and die sooner.

### Fisher information and the Cramér–Rao bound

With independent Gaussian noise of standard deviation σ, the information in n readings at (xᵢ, tᵢ) is:

$$I(\alpha) = \frac{1}{\sigma^2} \sum_{i=1}^{n} s(x_i, t_i; \alpha)^2$$

$$\operatorname{sd}(\hat\alpha) \ge \frac{1}{\sqrt{I(\alpha)}} = \frac{\sigma}{\sqrt{\sum_i s(x_i,t_i;\alpha)^2}}$$

The bound applies per dataset, so it can be computed for each seed's actual (xᵢ, tᵢ) in each window. It is zero at σ = 0, so it is informative at the noisy levels (primary σ = 0.01).

### What to work out

- [ ] Derive s(x, t; α) by hand and check it against a finite-difference derivative of the analytic solution.
- [ ] Find where each mode's sensitivity peaks, and say which modes are still informative in the early window (t ≈ 0.004–0.050) and the late window (t ≈ 0.150–0.196).
- [ ] Compute the bound for every seed and window at α = 0.65 and 1.35, and write down the predicted window ranking before running the evaluation fits.
- [ ] Note the caveats: the bound is for unbiased estimators, α is bounded to [0.1, 2.0], and FTCS adds grid bias. Near-bound estimates or clean-data errors can break the comparison.

## Timing and placement as one design question

A single map of |s(x, t; α)| over the rod and the time span answers both when and where to measure, so placement does not need a separate framework.

- **The map.** Plot |s| on x ∈ [0, 1], t ∈ [0, 0.2] for each test α, with the two windows marked. The bright regions are where a reading is worth the most.
- **Spatial structure.** Sensitivity is zero at the ends, where the temperature is fixed, and at the nodes of each sine mode (x = 0.5 for mode 2, x = 1/3 and 2/3 for mode 3). Readings there add little.
- **The catch.** For one unknown, the information-optimal design puts every reading at the brightest point of the map. That point moves with α, the very quantity being estimated. A design tuned for α = 0.5 can be poor if the truth is 1.35.
- **Robust design.** Compare three choices of 32 readings: scattered at random (the current protocol), concentrated at the optimum for one assumed α, and spread to maximize the worst-case or average information over the prior [0.1, 2.0]. This is the question an experimental physicist actually faces, and it makes good interview material.

This section is analysis, not new fits. The fits that test it belong after the application (see below).

## Uncertainty check

The bound turns "uncertainty-aware" from a label into a measurement: each estimator's actual spread can be compared with the smallest spread possible.

- **Efficiency.** For each method, α and window, compare the spread of α̂ across the 20 seeds with the average bound. A ratio near 1 means the estimator extracts nearly all the information; well above 1 means it wastes some.
- **Where the gap comes from.** A gap at σ = 0.01 that persists for FTCS points to grid bias, which a finer grid (nx = 128) can test. A gap only for the PINN points to optimization, which shows up as a larger spread across PINN seeds.
- **Intervals.** Report the seed-bootstrap interval the protocol already specifies for the paired late-minus-early difference, beside the bound's prediction for the same difference.
- **Honest limits.** Twenty seeds give a rough spread estimate, not a precise one. Report the ratio with its interval and say so.

## Research steps

1. Derive and test the analytic sensitivity and uncertainty calculation.
2. Record the predicted window ranking and plot sensitivity for the two test diffusivities.
3. Pilot the paired-window experiment, then freeze the protocol before evaluating the 480 fits.
4. Save the run CSVs, code commit, and protocol hash. Compare the estimators with the information bound and report its assumptions.
5. Use fresh seeds for any later comparison of sensor placement designs.
