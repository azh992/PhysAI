# Step 8 · Mac evaluation reproduction

A separate project verification on December 10, 2026 ran the full 480-fit matrix on a Mac with eight workers. The protocol file matched the frozen Linux evaluation byte for byte. All 480 run IDs matched, all fits succeeded on their first attempt, and there were no flags or near-bound estimates. Wall time was 391.8 seconds.

| Method | Matched fits | Median absolute change in α estimate | Largest absolute change |
| --- | ---: | ---: | ---: |
| FTCS | 240 | 1.19 × 10⁻¹⁴ | 2.79 × 10⁻¹² |
| PINN | 240 | 0.000171 | 0.25655 |

The primary FTCS results reproduced to the displayed precision, including the paired intervals and win counts. Both primary PINN intervals included zero again. Individual PINN estimates differed between environments, so this is a reproduction of the principal comparisons with cross-platform sensitivity in the neural optimizer.

Protocol SHA-256: `049746bc494258a00d7ff5c29d72f7b019df6b628bcafa05d24493d6c975709b`.

Mac CSV SHA-256: `d51f0e382ff56a69ff1ec53da2cae582ac9c8142cbcae284c877408000b78c72`.

The runner executed from an exported working tree, so its original metadata reports `unknown` for the Git commit. The diagnostic source files were checked against the published evaluation code. The raw Mac run and paired summary are in the portfolio. The frozen Linux record remains the primary evaluation. This run was performed for project verification and does not establish personal replication by Sasha.
