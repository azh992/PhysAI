# Step 7: frozen evaluation run and Stage 5 results

- Date: 2026-12-10
- Performed by: Project verification, at the mentor's request. The student has not yet reviewed or interpreted these results.
- Protocol SHA-256 `049746bc494258a00d7ff5c29d72f7b019df6b628bcafa05d24493d6c975709b`; code `c6bf5de` (tree `e2140b70db2b2e8e8883ae55d723c589a3de4781`), clean.
- Run once: 480 fits, 4,198 s on 2 workers (Intel Xeon @ 2.10 GHz). Nothing was re-run or changed after the results were seen.
- Records: `window-evaluation/` (runs CSV, metadata, protocol, Stage 5 summary, analysis script written before the results were seen).

## Run quality

All 480 fits succeeded on the first attempt: no errors, no nonfinite outputs, no estimates within 0.001 of a bound. Every stratum has 20 complete pairs.

## Primary result (σ = 0.01)

d = e_late − e_early, the paired difference in relative α error, in percentage points; positive favours the early window.

| α | Method | Median d | 95% bootstrap interval | Early / late wins |
| --- | --- | --- | --- | --- |
| 0.65 | FD | −0.09 | −0.46 to +0.26 | 9 / 11 |
| 0.65 | PINN | −0.06 | −0.47 to +0.57 | 9 / 11 |
| 1.35 | FD | +0.44 | +0.05 to +0.98 | 14 / 6 |
| 1.35 | PINN | +3.04 | −0.93 to +7.91 | 13 / 7 |

- **Fast diffusion (α = 1.35), FD: early readings are better**, and the interval excludes zero. This matches the Cramér–Rao prediction.
- **Slow diffusion (α = 0.65): no clear winner.** The median slightly favours late, as predicted, but the interval includes zero.
- Intervals are descriptive and unadjusted across strata, as the protocol states.

## Comparison with the theoretical bound (σ = 0.01)

Spread of the signed α error across the 20 seeds, against the mean Cramér–Rao bound for the same readings:

| α | Window | FD spread ÷ bound | PINN spread ÷ bound |
| --- | --- | --- | --- |
| 0.65 | early | 1.19 | 1.97 |
| 0.65 | late | 1.47 | 2.61 |
| 1.35 | early | 1.36 | 8.11 |
| 1.35 | late | 1.47 | 4.38 |

FD comes within roughly 1.2–1.5 times the bound, and its spread is smaller in the window the bound favours at both diffusivities (late at 0.65, early at 1.35). With 20 seeds each spread is itself uncertain by roughly ±16%.

## The PINN fails at α = 1.35

At α = 1.35 the PINN's estimates have a median of 1.045 (range 0.77–1.27) against the true 1.35: a bias of about −20%, with field errors of 11–14%. 1.05 is the midpoint of the prior bounds, where the PINN's α starts, so with the frozen training schedule α barely moves away from its starting value. This is not a near-bound effect and no fit was flagged. At α = 0.65 the PINN is usable but biased by about −1.3% and two to three times the bound. The cause has not been diagnosed; any diagnosis must be a separate, labelled experiment, not a change to this evaluation.

## Exploratory strata

- **σ = 0:** FD is better in the late window for all 20 seeds at both α, by about 0.06–0.09 points. That is the FTCS grid bias at early times seen in the pilot, now confirmed.
- **σ = 0.03:** same pattern as the primary stratum; FD at α = 1.35 favours early (interval +0.20 to +2.94).

## Correction to the step 3 prediction

The step 3 answer key said late readings at α = 0.65 "should give the smaller α error in essentially every paired seed". That overstated it. The bound is smaller for late readings in all 20 seeds, but each fit's actual error is one random draw, so with a bound ratio of about 0.67 late should win only somewhat more often than early, not every time. The prediction about spread held for FD; the per-seed claim was overstated.

## What the student should do with this

Read the run record, rerun `analyze_windows.py` and confirm the numbers, then write his own interpretation in `FINDINGS` and the paper. Questions worth his attention: why the PINN stalls at α = 1.35, how much of FD's gap to the bound is grid bias, and what 20 seeds can and cannot show.
