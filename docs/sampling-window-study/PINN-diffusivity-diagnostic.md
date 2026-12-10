# Post-evaluation diagnostic · PINN diffusivity underestimation

This exploratory check follows the [frozen evaluation](Step7-evaluation-results.md). It uses the same observation generator and solver code at commit `7e95271eb842d045dd82b15ee6f7787c61ad9e57`. The diagnostic results are separate from the frozen evaluation.

## What the data can identify

At true α = 1.35 and noise SD 0.01, all 40 archived PINN estimates were below the truth. The same observations recover α under both the finite-difference solver and a scalar least-squares fit of the analytic temperature solution.

| Window | Archived PINN median | Archived FD median | Analytic least-squares median |
| --- | ---: | ---: | ---: |
| Early | 1.0879 | 1.3477 | 1.3488 |
| Late | 1.0151 | 1.3435 | 1.3438 |

The analytic estimates covered 1.3140–1.3840 early and 1.3088–1.3830 late, over 20 seeds per window. This rules out lack of parameter information in these observations as an explanation for the size of the PINN bias.

## Mechanism and controls

The network predicts the field without α as an input. The observation loss therefore has no direct derivative with respect to α. The scalar is learned through the PDE residual evaluated on the network’s current field derivatives. The network can match the observations while its learned derivatives still support a different diffusivity.

The initial α is 1.05 and is fixed for 1,000 iterations. Checkpoints show clear movement after warm-up, so the estimate is neither frozen nor clipped. The separate control runs reuse the same observations, seeds, and 4,000-step schedule. Each changes only warm-up or observation-loss weight. For example, on seed 7200 in the late window, increasing the weight from 10 to 100 reduced observation RMSE from 0.0160 to 0.0087 while moving α farther from truth, from 1.0843 to 0.8920. A good observation fit alone therefore fails to certify parameter recovery.

Removing warm-up reduced the final α estimate in all four cases. Increasing observation weight improved observation RMSE in all four, but moved α farther from truth in both late cases. Neither change consistently recovered α.

These checks isolate the problem to the joint PINN training setup on this task. They do not establish whether architecture, collocation, schedule, or another optimization factor dominates across seeds. For this benchmark the analytic scalar fit is a positive control. Any redesigned PINN should be evaluated as a separate experiment.

See the [diagnostic log](PINN-diagnostic-log.txt) for the archived ranges, checkpoints, losses and observation errors.
