# Defect localization: results

- Project follow-up conducted at the mentor’s request on 2026-12-11. No independent student contribution is recorded.
- Run once: 720 fits, code `ee4c478` (clean), protocol `f4e72f69…5c8857`; 809 s on 2 workers, median fit 2.1 s. All 720 fits completed; none flagged or at a bound.
- Records: `results/runs.csv`, `results/metadata.json`, `results/analysis.txt` (pre-specified analysis), `results/posthoc_misfit_diagnostic.txt` (diagnostic added after the results were seen).

## Primary result (noise SD 0.01): how often the source was found (|x̂₀ − x₀| ≤ 0.05)

| Design | α | x₀ = 0.3 | x₀ = 0.55 | x₀ = 0.75 |
| --- | --- | --- | --- | --- |
| Scattered (32 points) | 0.6 | 20/20 | 20/20 | 20/20 |
| Scattered | 1.2 | 20/20 | 20/20 | 17/20 |
| Four sensors | 0.6 | 20/20 | 20/20 | 20/20 |
| Four sensors | 1.2 | 20/20 | 20/20 | 19/20 |
| Two sensors | 0.6 | 19/20 | **0/20** | 20/20 |
| Two sensors | 1.2 | 17/20 | 20/20 | **5/20** |

When found, the position error is small: median |x̂₀ − x₀| of 0.004–0.019 for scattered and four sensors, with α errors of 0.5–0.8%. Four sensors beat 32 scattered readings on position error in 11–14 of 20 paired seeds in every case.

## Against the predictions

1. **Four fixed sensors match or beat 32 scattered readings: supported.** Equal or higher find rates everywhere, smaller median errors, and more paired wins in every case.
2. **Two sensors fail when the source sits next to one: not supported.** At x₀ = 0.3 (beside the sensor at 1/3) they found it 19/20 and 17/20 times, against predicted 54% and 65%. The bound linearizes the readings around the truth; next to a sensor the reading's dependence on position is flat to first order but not to second, so the data still locate the source and the bound is too pessimistic (observed spread 0.34–0.43 of the bound).
3. **Faster diffusion makes localization harder: supported** for scattered and four sensors; median position error roughly doubles from α = 0.6 to 1.2.
4. **The bound is local and can mislead: supported, in both directions.** Too pessimistic next to a sensor; too optimistic where the fit fails (below).

## Two-sensor failures: the estimator, not the data

Two sensors failed where the bound predicted near-certain success: x₀ = 0.55 at α = 0.6 (0/20; every fit near x₀ ≈ 0.81, α error about 9%) and x₀ = 0.75 at α = 1.2 (5/20; the 15 missed fits landed at x₀ ≈ 0.58–0.64).

A post-hoc diagnostic compared the misfit at the fitted point with the misfit at the truth, on the same data:

- **x₀ = 0.55, α = 0.6:** the truth fits 1.4–3.1 times better than the fitted point in all 20 seeds. On noise-free data the fit still lands at x₀ = 0.813 with 58 times the truth's rms misfit. The information was in the data; the 8 × 17 scan with three local refinements did not reach the right basin.
- **x₀ = 0.75, α = 1.2:** the truth fits better in 10 of 20 noisy seeds and on noise-free data, so this is mostly the same estimator failure, with some genuine near-ambiguity under noise.

Conclusion: with two sensors, the misfit has a narrow valley in (α, x₀) that a coarse scan can miss. A finer scan or more restarts is the obvious fix, but it would be a new, separately labelled experiment; this frozen run stays as it is.

## Secondary (noise SD 0.03)

Find rates drop as predicted: 6–18 of 20 for scattered, 8–19 for four sensors, and 4–16 for two sensors. Four sensors still beat scattered in 10–13 of 20 paired seeds. Far-off fits (|x̂₀ − x₀| > 0.2) appear at α = 1.2 for all designs, and the two-sensor failure at x₀ = 0.55 persists (15 of 20 far off). Spread-to-bound ratios below 1 here are partly a selection effect: they are computed only over found fits.

## Limits

One synthetic rod, a known source shape and strength, one fixed source in time, independent Gaussian noise, one estimator with a coarse global scan, and 20 seeds per cell. The accelerator connection is an analogy only, as the Accelerator-relevance note in the packet says: this is not a facility model and uses no measured data.
