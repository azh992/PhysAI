# Step 6 · Paired sampling windows and pilot

The window study reuses the inverse solvers and supplies paired observations with the same positions and noise and different sampling times. Both estimators receive the same observations within each window. The pilot and evaluation use separate seeds.

```sh
uv run --locked physai windows pilot --out results/window-pilot --workers 2
```

The full suite passed independently with **35 tests in 18.04 seconds**, including seven new window-study cases. The development report also records matching non-runtime values in a quick benchmark comparison and one intermittent failure in the existing timing-sensitive CLI test.

The supplied pilot ran **24 fits** at α = 0.5 using seeds 7100–7101. It took **204.7 seconds** on two workers. Median fit times were 0.26 seconds for finite differences and 33.1 seconds for the PINN. The two-seed pilot is a development check. The [raw results](window-pilot/window_runs.csv), [protocol](window-pilot/protocol.json), and [metadata](window-pilot/metadata.json) are preserved with the original working-tree marker.

Step 7 remains pending. Record the signed, dated evaluation protocol and its full hash before running the 480-fit evaluation from a clean checkout.
