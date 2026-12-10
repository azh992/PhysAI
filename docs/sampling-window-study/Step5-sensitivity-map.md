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
