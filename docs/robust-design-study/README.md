# Robust-design test: where to put 32 readings when α is unknown

- Project follow-up conducted at the mentor’s request on 2026-12-11. This record does not establish an independent student contribution.
- Script: `robust_design.py` (reuses `physai` analytic solution, information module and `fit_and_score`).

## What was frozen before the fits, and what was not

Commit `ecb3370` froze the script, the settings, the two fixed designs and every predicted bound (`designs.json`, protocol SHA-256 `f338fa03988905af75989802238d00197b6486202e1462a3498c929220efbb3a`) before any fit was run. This written record, including the three predicted outcomes and the analysis plan below, was meant to be committed with it but was not: it was added after the run. The predicted outcomes restate what the committed bounds imply; the analysis follows the timing study's Stage 5 rules.

## Question

Does spreading readings to protect against the worst plausible α beat both random placement and a placement optimised for a single assumed α?

## Designs (32 readings each)

| Design | Placement |
| --- | --- |
| Random | x uniform on [0.02, 0.98], t uniform on [0.004, 0.196], drawn per seed |
| Single-α optimal | All 32 readings at the point of greatest information for α = 1.05 (the prior midpoint): x = 0.36, t = 0.06 |
| Prior-robust | Maximises the worst-case information about log α over α ∈ [0.1, 2.0] (linear program on a 49 × 49 candidate grid, 40 prior values, rounded to 32 readings). Result: two points, one early (x = 0.32, t = 0.028) and one late (x = 0.24, t = 0.196) |

The robust design hedges between the two windows the timing study compared.

## Evaluation

- α ∈ {0.15, 0.6, 1.05, 1.8}; seeds 7300–7319 (fresh); noise SD 0.01 (primary) and 0.03.
- Pairing: for each seed, all three designs share the same noise draws z; the random design uses that seed's x and t.
- Estimator: bounded FTCS least squares only (nx = 64), as in the benchmark. The PINN is excluded because its failure at high α (Step 7) would confound a test of the design.
- 480 fits, run once with code `ecb3370` (clean).
- Change before freezing: the evaluation α set was (0.3, 1.05, 1.8) when the bounds were first computed. It was widened to include α = 0.15 and 0.6 because the single-α design's bound is worst at low α, which the original set barely probed. No fit had been run.

## Predictions (Cramér–Rao bound on relative sd of α̂, noise SD 0.01; from `designs.json`)

| α | Random (median over seeds) | Single-α optimal | Prior-robust |
| --- | --- | --- | --- |
| 0.15 | 1.14% | 1.20% | 0.64% |
| 0.6 | 0.77% | 0.51% | 0.64% |
| 1.05 | 0.75% | 0.47% | 0.64% |
| 1.8 | 0.89% | 0.50% | 0.67% |

Over the whole prior the worst bound is 1.72% for the single-α design (at α = 0.1) and 0.69% for the prior-robust design.

Implied outcomes:

1. Prior-robust beats random at every tested α.
2. Single-α optimal beats prior-robust at α = 0.6, 1.05 and 1.8; prior-robust beats it at α = 0.15.
3. Across the tested α, prior-robust has the smallest worst-case error.

## Analysis

Primary: at noise SD 0.01, for each α, the paired differences in relative α error robust − random and robust − single (negative favours robust): median, 95% seed-bootstrap interval (10,000 resamples, PCG64 seed 9301), win counts. Secondary: median error per design and α, its maximum over the tested α, the same at noise SD 0.03, and spread against the bound. As in the timing study, a bound describes spread, so per-seed wins are expected to be frequent, not universal.

Known risk: the FTCS grid bias seen at early times may affect the robust design's early point (t = 0.028) more than the others.

## Results

See `RESULTS.md`.
