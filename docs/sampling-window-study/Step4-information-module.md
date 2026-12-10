# Step 4 · Sensitivity and information module

Step 4 implements the sensitivity and precision calculations derived in [Step 3](Step3-worksheet.md).

| Function | Purpose |
| --- | --- |
| `sensitivity` | Evaluates the analytic temperature derivative with respect to thermal diffusivity at the observation points. |
| `fisher_information` | Sums squared sensitivities and divides by the noise variance for independent Gaussian readings. Requires positive noise standard deviation. |
| `crb_sd` | Computes the Cramér–Rao lower bound on the standard deviation of an unbiased diffusivity estimate. |

## Verification

The development run reported 28 passing tests, including 22 existing tests and six new test cases. The checks compared sensitivity against centered finite differences, verified zero sensitivity at the initial time and rod endpoints, recovered the single-mode peak time, and confirmed that tripling the noise standard deviation triples the bound.

At noise SD 0.01, the development calculation reproduced the Step 3 median relative bounds:

| Diffusivity α | Early window | Late window |
| --- | --- | --- |
| 0.65 | 1.00% | 0.68% |
| 1.35 | 0.81% | 1.06% |

The figures describe theoretical precision across the sampled designs. Fitted performance will be measured in the paired-window evaluation.

## Repository status

The development results are recorded here. The implementation and its test suite are pending adoption into the repository. The intended locations are `src/physai/information.py` and `tests/test_information.py`.
