# Robust-design test: results

- Project follow-up conducted at the mentor’s request on 2026-12-11. This record does not establish an independent student contribution.
- Run: 480 FTCS fits, once, code `ecb3370` (clean), protocol `f338fa03…efbb3a`; 53 s on 2 workers. All 480 fits succeeded; none flagged or within 0.001 of a bound.
- Records: `results/runs.csv`, `results/metadata.json`, `results/analysis.txt`.

## Primary result (noise SD 0.01)

Paired difference in relative α error, prior-robust minus the other design, in percentage points (negative favours robust); 95% seed-bootstrap intervals, 20 seeds.

| α | Robust − random | Robust wins | Robust − single-α | Robust wins |
| --- | --- | --- | --- | --- |
| 0.15 | −0.29 (−0.83 to −0.02) | 14 / 20 | −0.38 (−0.62 to −0.24) | 17 / 20 |
| 0.6 | −0.10 (−0.18 to +0.03) | 13 / 20 | +0.11 (+0.03 to +0.18) | 3 / 20 |
| 1.05 | −0.11 (−0.18 to +0.08) | 13 / 20 | +0.14 (+0.01 to +0.25) | 5 / 20 |
| 1.8 | −0.25 (−0.49 to +0.06) | 13 / 20 | +0.11 (−0.15 to +0.30) | 9 / 20 |

Median relative α error (%):

| Design | α = 0.15 | 0.6 | 1.05 | 1.8 | Worst |
| --- | --- | --- | --- | --- | --- |
| Random | 0.79 | 0.56 | 0.63 | 0.83 | 0.83 |
| Single-α optimal (α = 1.05) | 0.90 | 0.38 | 0.35 | 0.36 | 0.90 |
| Prior-robust | 0.52 | 0.40 | 0.41 | 0.39 | **0.52** |

## Against the predictions

1. **Prior-robust beats random at every tested α: supported in direction, clear only at α = 0.15.** The median favours robust at all four α (13–14 wins of 20), but three of the four intervals include zero.
2. **Single-α optimal beats robust near its design value; robust beats it at low α: supported.** Single-α wins at α = 0.6 and 1.05 (intervals exclude zero) and narrowly at 1.8 (interval includes zero); robust wins at α = 0.15 (17 of 20, interval excludes zero).
3. **Prior-robust has the smallest worst-case error: supported.** 0.52% against 0.83% (random) and 0.90% (single-α).

The trade-off is the one the theory describes: optimising for one α buys about a 0.1-point gain near that α and costs about 0.4 points when the guess is wrong. The robust design gives up a little at the design α to protect the whole prior range.

## Efficiency

FTCS spread was 0.95–1.13 times the Cramér–Rao bound for all three designs at both noise levels, and bias stayed under 0.21% in magnitude. The robust design's early reading (t = 0.028) did not show the grid bias that was the known risk. With 20 seeds, each spread is uncertain by roughly ±16%, so ratios slightly below 1 are sampling noise.

## Secondary (noise SD 0.03)

The same pattern, with wider intervals: robust beats single-α at α = 0.15 (−1.11 points, −1.82 to −0.72; 17 of 20), single-α beats robust at α = 0.6 (+0.24, +0.16 to +0.38; 20 of 20), and the worst median error is 1.61% (robust), 2.57% (random) and 2.69% (single-α).

## Limits

One synthetic model, one estimator (FTCS), fixed solver settings, a 49 × 49 candidate grid, 20 seeds and descriptive, unadjusted intervals. The optimal designs repeat readings at one or two points, which assumes independent noise between repeats; a real sensor would need distinct positions or times. The PINN was not tested. The written predictions were committed after the run (see `README.md`); the designs and predicted bounds were committed before it.
