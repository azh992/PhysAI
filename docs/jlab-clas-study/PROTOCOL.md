# CLAS angular-coverage protocol

Use CLAS Physics Database measurement E16M25, kaon–Lambda photoproduction at W = 1.945 GeV, a single energy slice selected from experiment E89-004 before inspecting its angular cross sections. The observable is dσ/dcos(θ) for the outgoing kaon.

1. Plot all published bins with the stated uncertainties.
2. Fit the same descriptive quadratic in z = cos(θ) by inverse-variance weighted least squares to all angular bins and to forward bins with z ≥ 0. Use the reported statistical errors for weights if separately available. Document any source uncertainty limitation.
3. Compare predictions at z = −0.5, 0, and +0.5 and compare both fits against the backward bins using standardized residual RMSE. The backward-bin comparison is out of range for the forward-only fit. The all-bin residual is an in-sample reference.
4. Propagate the supplied uncorrelated measurement variances through each linear fit. Treat these intervals as conditional on the polynomial and error model.

Prediction: forward-only coverage will give less precise backward predictions. The direction of any shift is exploratory. This is a sensitivity exercise in angular coverage, not a new cross-section measurement or a model of production dynamics.

[CLAS measurement E16M25](https://clas.sinp.msu.ru/cgi-bin/jlab/msm.cgi?eid=16&mid=25&data=on)
