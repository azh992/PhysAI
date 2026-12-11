# Defect localization: can sparse readings find a small heat source?

- Project follow-up conducted at the mentor’s request on 2026-12-11. No independent student contribution is recorded.
- Code: `src/physai/defect.py` (forward model, estimator, bounds) with `tests/test_defect.py`; runner `defect_study.py`.
- This record, the designs and every prediction were committed before any fit was run.

## Question

With a second hidden quantity, the position x₀ of a small heat source, can 32 noisy readings recover both x₀ and the diffusivity α? And does it matter whether the readings come from scattered points or from a few fixed sensors?

## Forward model (new)

u_t = α u_xx + q exp(−(x − x₀)² / (2w²)) on x ∈ [0, 1], t ∈ [0, 0.2], with zero boundaries and the benchmark's initial state. The source strength q = 5 and width w = 0.04 are known; α ∈ [0.1, 2.0] and x₀ ∈ [0.1, 0.9] are unknown. The source adds 0.09–0.14 to the temperature by t = 0.2, against noise SD 0.01 or 0.03.

- **Truth:** exact eigenfunction series (60 modes).
- **Estimator:** FTCS with the source term (nx = 64), fitted from data alone: an 8 × 17 scan over (log α, x₀), then bounded least squares from the best three scan points.
- **Verified before the study** (tests): the series equals the benchmark's analytic solution with no source and at t = 0, reaches the correct forced steady state, and FTCS converges to it at second order (error 8 × 10⁻⁴ at nx = 64); noise-free data recovers α and x₀ to within 0.5%.

## Experiment

| Design (32 readings) | Readings |
| --- | --- |
| Scattered | 32 random (x, t) per seed, x ∈ [0.02, 0.98], t ∈ [0.004, 0.196] |
| Four sensors | x = 0.2, 0.4, 0.6, 0.8, each read at 8 times from t = 0.025 to 0.2 |
| Two sensors | x = 1/3, 2/3, each read at 16 times from t = 0.0125 to 0.2 |

- Truth: α ∈ {0.6, 1.2}, x₀ ∈ {0.3, 0.55, 0.75}; noise SD 0.01 (primary) and 0.03; seeds 7400–7419 (fresh). 720 fits.
- Pairing: all designs of a seed share the same noise draws.
- **"Found"** means |x̂₀ − x₀| ≤ 0.05, about one source width. Fixed before any fit.
- Protocol SHA-256: `f4e72f69ff8663fd8a2395713a94fcc743174645f9c25d87507868f88a5c8857` (settings and designs). Full bounds in `predictions.json`.

## Predictions (Cramér–Rao bound on the sd of x̂₀, and the find rate it implies, noise SD 0.01)

| Design | α | x₀ = 0.3 | x₀ = 0.55 | x₀ = 0.75 |
| --- | --- | --- | --- | --- |
| Scattered | 0.6 | 0.011 (100%) | 0.010 (100%) | 0.013 (100%) |
| Scattered | 1.2 | 0.021 (98%) | 0.019 (99%) | 0.024 (96%) |
| Four sensors | 0.6 | 0.008 (100%) | 0.008 (100%) | 0.010 (100%) |
| Four sensors | 1.2 | 0.016 (100%) | 0.016 (100%) | 0.019 (99%) |
| Two sensors | 0.6 | **0.068 (54%)** | 0.007 (100%) | 0.010 (100%) |
| Two sensors | 1.2 | **0.053 (65%)** | 0.013 (100%) | 0.019 (99%) |

At noise SD 0.03 every bound triples; implied find rates fall to 51–89% (scattered), 61–95% (four sensors) and 19–98% (two sensors).

Predicted outcomes:

1. **Sparse sensors can find the source** at noise SD 0.01: four fixed sensors match or beat 32 scattered readings everywhere.
2. **Two sensors fail when the source sits next to one of them** (x₀ = 0.3, beside the sensor at 1/3): the reading barely changes as the source moves slightly either way, so its position is poorly determined. Elsewhere two sensors do well.
3. **Faster diffusion makes localization harder:** the x₀ bound roughly doubles from α = 0.6 to 1.2.
4. **The bound is local.** It assumes an efficient, unbiased fit near the truth; local minima or a fit landing on the wrong side of a sensor would lower the find rate below these numbers, most likely for two sensors.

## Analysis (fixed in advance)

Primary, at noise SD 0.01: the find rate per design and truth (with a 95% Wilson interval), the median |x̂₀ − x₀|, and the median relative α error. Paired comparisons between designs use the same seeds (win counts of smaller |x̂₀ − x₀|). Secondary: the same at noise SD 0.03, spread of x̂₀ against its bound for found fits, and fits that land far away (|x̂₀ − x₀| > 0.2), which indicate local minima.

## Scope

The accelerator connection is an analogy only, as the Accelerator-relevance note in the packet says: this is a synthetic rod with a known source shape and strength, not a facility model or measured data.

## Results

See `RESULTS.md`.
