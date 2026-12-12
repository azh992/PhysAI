# Jefferson Lab CLAS angular-coverage study

This study uses [CLAS measurement E16M25](https://clas.sinp.msu.ru/cgi-bin/jlab/msm.cgi?eid=16&mid=25&data=on), a published kaon–Lambda photoproduction cross-section table at W = 1.945 GeV. The [protocol](PROTOCOL.md) was committed before inspecting the angular values. The question is how much predictions change when the same model sees only forward-angle measurements.

![CLAS published measurements and angular fits](results/angular-coverage.png)

| Fit | Bins used | Predicted cross section at cos(θ) = −0.5 | Statistical fit SD |
| --- | ---: | ---: | ---: |
| All angles | 18 | 0.561 μb | 0.017 μb |
| Forward angles only | 10 | −0.207 μb | 0.197 μb |

The measured value at that angle was **0.553 ± 0.041 μb** (statistical error). The forward-only fit’s uncertainty was **11.3 times larger** there, and its negative estimate is unphysical. The quadratic describes the selected measurements locally but cannot be trusted to predict an unobserved angular region. The error bars and bands use the table’s statistical uncertainties. The source separately reports systematic uncertainties of about 8% for most bins and 11% in the forward-most bin. The bands omit those systematics and model-form error.

The plot reconstructs the published measurement points with their statistical error bars and adds the two fits. The [summary](results/summary.json) preserves predictions at all three specified angles and the backward-bin residual checks. The project connects to PhysAI by showing how coverage affects an inferred quantity even when the model and fitting method stay fixed.

## Reproduce

From the repository root:

```sh
uv sync --locked
uv run --locked python docs/jlab-clas-study/analyze_clas.py docs/jlab-clas-study/measurement.tsv results/jlab-clas
```

Data source: CLAS Physics Database, E89-004, measurement E16M25. Related publication: [Bradford et al., Physical Review C 73, 035202 (2006)](https://doi.org/10.1103/PhysRevC.73.035202). This analysis is a separate project follow-up.
