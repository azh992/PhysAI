# Step 3 · Sensitivity, Fisher information, and sampling-window prediction

This analysis compares the theoretical precision of early and late temperature readings for estimating thermal diffusivity using the [staged protocol](Staged-experimental-design.md).

## Derivation

The analytic temperature is $u(x,t;\alpha)=\sum_{k=1}^{3}b_k e^{-\alpha\lambda_k t}\sin(k\pi x)$, where $b=(1,0.5,0.25)$ and $\lambda_k=(k\pi)^2$. Differentiating each exponential with respect to diffusivity gives

$$s(x,t;\alpha)=\frac{\partial u}{\partial\alpha}=-\sum_{k=1}^{3}b_k\lambda_k t e^{-\alpha\lambda_k t}\sin(k\pi x).$$

The time-dependent factor of each mode is $t e^{-\alpha\lambda_k t}$. Its derivative is $e^{-\alpha\lambda_k t}(1-\alpha\lambda_k t)$, so each mode's sensitivity magnitude peaks at $t_k^*=1/(\alpha\lambda_k)$ wherever its spatial factor is nonzero.

For fixed observation locations and times, let $y_i=u_i+\epsilon_i$ with independent $\epsilon_i\sim N(0,\sigma^2)$. Differentiating the Gaussian log likelihood gives the score $\sum_i(y_i-u_i)s_i/\sigma^2$. Since the residuals are independent with variance $\sigma^2$, the expected squared score is $I(\alpha)=\sum_i s_i^2/\sigma^2$. The relative standard-deviation bound for an unbiased estimator is

$$\frac{\operatorname{sd}(\hat\alpha)}{\alpha}\geq\frac{\sigma}{\alpha\sqrt{\sum_i s_i^2}}.$$

## Pre-evaluation prediction

The calculation uses 32 readings per window, noise SD 0.01, and the 20 paired observation seeds 7200–7219. Early samples are at $t\in[0.004,0.050]$ and late samples at $t\in[0.150,0.196]$.

| α | Median early bound | Median late bound | Window with lower bound |
| --- | --- | --- | --- |
| 0.65 | 1.00% | 0.68% | Late in 20 of 20 designs |
| 1.35 | 0.81% | 1.06% | Early in 19 of 20 designs |

At α = 0.65, the first mode peaks around $t=0.156$, inside the late window. At α = 1.35, it peaks around $t=0.075$, between the windows, while modes 2 and 3 peak inside the early window. The bound uses the combined sensitivity at the actual sample points. These counts describe theoretical precision across paired designs. The evaluation measures whether the fitted estimators follow the predicted ranking.

## Evaluation

The predicted ranking is late at α = 0.65 and early at α = 1.35. The evaluation will compare paired absolute diffusivity errors for finite-difference least squares and a physics-informed neural network. Estimator bias, grid discretization, parameter bounds, and optimization can affect the observed ranking. The derivation and prediction are complete. The evaluation fits remain pending.
