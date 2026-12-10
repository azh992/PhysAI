# Step 5 · Sensitivity map

![Two-panel sensitivity map for diffusivities 0.65 and 1.35](Step5-sensitivity-map.png)

The shared colour scale shows the magnitude of the analytic derivative of temperature with respect to diffusivity. Darker points respond more strongly to a change in diffusivity. The boxes mark the early and late sampling windows and the dashed lines mark the first-mode sensitivity peaks.

| Diffusivity | Peak time of first mode | Maximum sensitivity on map | Predicted preferred window |
| --- | --- | --- | --- |
| 0.65 | 0.156 | 0.59 | Late |
| 1.35 | 0.075 | 0.28 | Early |

At the initial time the temperature is independent of diffusivity. The rod ends are fixed at zero throughout. At early times higher modes shift the sensitive region and can cancel locally. The first mode dominates later, with the highest sensitivity near the middle of the rod. For α = 0.65 its peak falls inside the late window. For α = 1.35 it peaks between the windows, and the late window samples its decay. The paired predictions come from summing squared sensitivities over the actual observation points, as described in [Step 3](Step3-worksheet.md).

## Reproduce the figure

From the repository root:

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python docs/sampling-window-study/sensitivity_map.py results/step5/Step5-sensitivity-map.png
```

The script uses the [Step 4 module](../../src/physai/information.py) and writes PNG and PDF outputs. The plot is analytic and requires no fits.

## Independent run and journal

Sasha’s independent run, dated journal entry, and spoken explanation are pending. Record the date, commit SHA, command, test results, output path, and observed peak times. In the journal, explain the pale edges, early curved stripe, and shift toward the rod’s centre. Then give a 60-second explanation of what darker means, why the preferred window flips, and what the later fit evaluation will test.

## Verification record · December 10, 2026

The Step 5 figure was regenerated for Sasha’s project using the committed plotting script and Step 4 implementation. The check used Python 3.12.16 and cached dependencies from the lockfile. The full suite passed with **28 tests**. The run wrote both PNG and PDF.

PNG SHA-256: `bcaf9e3ae59ea29309628573b615200a1fb656724610ca6ce43dbe4b0e9f0ebb`. PDF SHA-256: `dec705b53bf24ab5035d92da380852707db7ce4e2dcd7d01e659ed1a3a607fe3`. These checksums identify the verification outputs. PDF metadata can vary by run.

### Explanation for discussion

Darker blue means a small change in diffusivity produces a larger change in temperature. The initial conditions and fixed rod ends explain the pale edges. Early in time, higher modes can reinforce or cancel one another, creating the curved pattern. Later, the first mode dominates and the most sensitive region moves toward the centre. At α = 0.65 the first-mode peak is at 0.156, inside the late window. At α = 1.35 it is at 0.075, between the windows, and the late window samples the decay. The paired designs therefore predict late at 0.65 and early at 1.35. The later fits will test whether the estimators follow that prediction.

This record documents the project verification. Sasha’s independent run, personal journal entry, and spoken explanation remain pending.
