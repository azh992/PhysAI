# Heat-equation sensitivity and sampling-window prediction

## Temperature sensitivity

For the dimensionless one-dimensional heat equation, the benchmark solution is

$$u(x,t;\alpha)=\sum_{k=1}^{3}b_k e^{-\alpha\lambda_k t}\sin(k\pi x),\qquad \lambda_k=(k\pi)^2.$$

Only the exponential depends on diffusivity. Differentiating gives

$$s(x,t;\alpha)=\partial_\alpha u=-\sum_k b_k\lambda_k t e^{-\alpha\lambda_k t}\sin(k\pi x).$$

At a location where a mode's spatial factor is nonzero, its sensitivity magnitude is proportional to $t e^{-\alpha\lambda_k t}$. Differentiation in time gives $e^{-\alpha\lambda_k t}(1-\alpha\lambda_k t)$, which changes sign from positive to negative at $t_k^*=1/(\alpha\lambda_k)$. For the first mode, this is approximately 0.156 at α = 0.65 and 0.075 at α = 1.35.

## Fisher information

Let each reading be $y_i=u(x_i,t_i;\alpha)+\epsilon_i$, with independent Gaussian noise of variance $\sigma^2$. At fixed sampling points the score is $\sum_i(y_i-u_i)s_i/\sigma^2$. Its variance is $I(\alpha)=\sum_i s_i^2/\sigma^2$, because cross terms vanish by independence and zero mean. For an unbiased estimator, the relative standard-deviation bound is

$$\frac{\operatorname{sd}(\hat\alpha)}{\alpha}\geq\frac{\sigma}{\alpha\sqrt{\sum_i s_i^2}}.$$

## Paired designs

| α | Early median bound | Late median bound | Prediction |
| --- | ---: | ---: | --- |
| 0.65 | 1.00% | 0.68% | Late |
| 1.35 | 0.81% | 1.06% | Early |

Each window has 32 observations. The medians summarize 20 paired designs at noise SD 0.01. The first-mode peak falls within the late window for α = 0.65 and between the two windows for α = 1.35. The bound sums the squared combined sensitivity at the actual sample points. It describes estimator dispersion under the model, and individual paired errors can go either way.

[Study findings and evaluation evidence](https://github.com/azh992/PhysAI/blob/main/docs/sampling-window-study/FINDINGS.md)
