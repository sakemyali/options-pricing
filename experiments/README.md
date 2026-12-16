# Neural control variates against classical variance reduction for Asian options

A short write-up of two experiments in this repository. It has not been peer reviewed or published.

## Abstract

Can a neural network, used as a control variate, price an arithmetic Asian option more cheaply than the best classical variance reduction? We measure cost as efficiency, 1 / (variance × time). In a one-asset Black-Scholes study, the network lost, reaching 0.41 of the efficiency of antithetic pairs with the geometric control. In a ten-asset Heston study that follows El Filali Ech-Chafiq, Lelong and Reghai [1], a network trained on what the best classical controls leave wins once trained. On realistic Heston parameters its efficiency is 1.90 times the best classical method's (95% interval 1.68 to 2.13). On the paper's parameters it is 1.41 times (1.25 to 1.60). Rerun from scratch with new seeds, the ratios are 1.61 and 1.32. With training time counted it loses. At a standard error of 0.01 (0.01% of the spot), training pays back only after about 393,000 pricings on the realistic case and 34 million on the paper's case. On its own, without the classical controls, the paper's network loses to them in both cases.

## The question

Network control variates are usually compared with plain Monte Carlo. We ask whether one beats the strongest classical method we can build on the same hardware, and where the line is.

## Models and option

**Study 1** (`results/asian/`): one asset under Black-Scholes, S = K = 100, r = 0.05, 12 monthly dates. The base case has σ = 0.2 and T = 1, the hard case σ = 0.5 and T = 3. C++ on one CPU core.

**Study 2** (`results/heston/`): ten assets with equal weights, spot 100, pairwise correlation 0.75, strike 100, r = 0.05 and T = 1. The payoff is the discounted call on the average over 10 dates and all assets. Each variance follows dv = κ(θ − v)dt + ν√v dW, with correlation γ to its own asset and otherwise independent noise, as in the paper. Euler steps on log S with full truncation of the variance [4] keep E[S_t] = S_0 e^{rt} exact, and every method prices this discrete model.

- Case A, the paper's parameters: κ = 2, θ = v0 = 0.04, ν = 0.01, γ = −0.2, 100 steps a year, 2,000 normals per path. The paper's section 5.3 does not give the option, rate, correlation or time grid. We took the option and the correlation from its section 5.1. We assumed r = 0.05, which matches its Black-Scholes basket price. We assumed 100 steps a year because the paper says its Heston inputs are twice its local-volatility inputs, which used 100 steps.
- Case B, realistic: the S&P 500 fit of Bakshi, Cao and Chen [2] as quoted by Gatheral [3]: κ = 1.15, θ = v0 = 0.04, ν = 0.39, γ = −0.64. Finer grid: 250 steps a year, 5,000 normals per path. These values were committed before any result on case B.

## Methods

Every estimator averages f − β·(c − E[c]), where f is the payoff and the controls c have known means. The coefficients β come from least squares on a pilot sample drawn with training seeds, so the estimator is unbiased whatever β is.

Classical controls:

- `geo`: the geometric average over dates and assets of a Black-Scholes basket driven by the same asset Brownian increments. Its variance at each step is the mean Heston variance θ + (v0 − θ)e^{−κt}. Its log is Gaussian, so a call on it has a closed form.
- `multi`: `geo`, plus geometric calls at 0.9K and 1.1K and the arithmetic averages of the Heston and the Black-Scholes baskets.
- `fit1d`: the ablation. It is the paper's construction with the direction fixed to the geometric control's direction and no network. The fit is a piecewise-linear spline with 24 knots in the standardised log geometric average, and its mean under a normal law has a closed form.
- `multi_fit1d`: both of the above.

Each control set is combined with plain, antithetic and randomized Sobol sampling. Sobol points get a random digital shift per randomization, dimensions ordered by the principal components of the asset Brownian paths, on all dimensions or on the leading 16, 64 or 256 only. Its error comes from independent shifts.

Network (method 2 of [1]): H(Z) = h(WZ), where W has n rows without bias and h is a small multilayer perceptron with SiLU activations. Since WZ is Gaussian with covariance WWᵀ, E[H] is an n-dimensional integral. We compute it on a composite Gauss-Legendre grid over [−7, 7]^n in whitened coordinates. For every trained network, a grid two thirds as fine changes the mean by at most 1.3e-6, against standard errors of 8.5e-5 and above for one pricing of the methods compared in the final runs. A brute-force mean from 2^24 samples agrees within 2.3 of its standard errors. The network is trained either on the payoff, as in the paper, or on what the best classical controls leave, in which case it is added to them. Sizes run from about 4,000 (case A) or 10,000 (case B) to 8.4 million parameters with 2 directions, and from 1 to 4 directions at width 64. Each network gets 4,000 Adam steps of 8,192 fresh paths.

A shared network takes strike (90 to 110), volatility (0.15 to 0.30) and correlation (0.5 to 0.9) as extra inputs, and is compared at five points with networks retrained at each point.

Everything runs in float32 on one RTX 6000 Ada GPU in a Linux server (AMD EPYC 9224). One fused Triton kernel generates the normals, simulates the paths and computes the projections WZ for every method.

## Protocol and rule

The rule is in `heston_basket/config.json`, committed before any case B result and not changed afterwards:

- every configuration is priced 200 times on selection seeds;
- each side's most efficient method is priced again 1,000 times on final seeds;
- "the network wins" if the lower end of the 95% bootstrap interval of the efficiency ratio is above 1.

The ratio is also reported for one pricing at standard error 0.01 including setup time (pilot, Sobol table, training, quadrature). Seeds for each purpose come from disjoint ranges. Timings are synchronised after warm-up, batch size is tuned per method, and no other process used the GPU while timing.

## Results

| case | best classical | best network | ratio, 95% interval | rerun | with setup | payback, pricings |
| --- | --- | --- | --- | --- | --- | --- |
| A | antithetic, `multi_fit1d` | antithetic, `multi_fit1d` + residual network, 2 directions, 4,337 parameters | 1.41 [1.25, 1.60] | 1.32 [1.16, 1.49] | 0.068 | 33,563,578 |
| B | antithetic, `multi_fit1d` | antithetic, `multi_fit1d` + residual network, 4 directions, 24,545 parameters | 1.90 [1.68, 2.13] | 1.61 [1.42, 1.83] | 0.026 | 393,336 |

Selection seeds, efficiency relative to the best classical method:

| method | A: variance ratio vs plain | A: efficiency | B: variance ratio vs plain | B: efficiency |
| --- | --- | --- | --- | --- |
| plain | 1 | 0.00006 | 1 | 0.0078 |
| plain, `geo` | 1,317 | 0.074 | 8.5 | 0.066 |
| plain, `fit1d` (ablation) | 1,612 | 0.085 | 23.3 | 0.18 |
| antithetic, `multi_fit1d` | 19,550 | 1 | 135.7 | 1 |
| Sobol, all dimensions, `multi_fit1d` | 115,000 | 0.40 | 740.2 | 0.36 |
| best payoff network, as in [1], plain sampling | 2,582 | 0.12 | 55.0 | 0.33 |
| best residual network | 39,840 | 1.67 | 369.3 | 2.04 |

![Variance ratio and efficiency against network size](../results/heston/size_B.png)

On case A, the paper's network removes more variance than the paper reports, 2,582 against 502 times plain. Its cost ratio, though, is 410 against their 1.27: on a GPU, the 634,000 plain paths that reach a standard error of 0.01 take 0.012 s, while training takes 3.8 s.

Over the five shared-network points, the shared network reaches 0.53 to 1.14 of the classical efficiency, and per-point networks reach 0.63 to 1.32. Both were trained on the payoff and added to `multi_fit1d`.

Study 1: the best network reached 0.41 of the efficiency of antithetic pairs with the geometric control, the 1,217-parameter one 0.055. It removed 2.6 times more variance than the geometric control on the base case, but running it at every date on a CPU cost more than it saved (`results/asian/tables.md`).

## Discussion

The network wins only on top of the classical controls. Alone, it reaches at most 0.31 (case A, with Sobol points) and 0.33 (case B) of their efficiency. The classical controls see the paths through a Black-Scholes proxy. On case B, with stochastic volatility, they still leave 1/136 of the plain variance. A few learned directions pick up how the payoff depends on the variance paths. More directions helped on case B (efficiency 0.91, 1.33, 1.82 and 2.04 of classical for 1 to 4 directions). On case A, where volatility is almost constant, the gain stopped at two directions. On case B the network adds 30% to the time of a pricing, which is why a 2.5-times variance gain becomes a 1.9-times efficiency gain.

Bigger did not help: past about ten thousand parameters variance falls little and inference cost grows. The 8.4-million-parameter residual network reached 0.08 of classical on case B.

So the line has three parts: structure that a closed-form control cannot see (case A wins by less than case B), the network added to the best classical controls, and training amortised over hundreds of thousands of pricings at this precision. The shared network did not remove the need to retrain.

## Limits

- One option family, one GPU, float32. The Euler discretisation bias is not studied, since every method prices the same discrete model.
- A fixed training budget and no hyperparameter search. The large networks may be undertrained.
- The classical side has no two-dimensional fit along a hand-picked variance direction and no conditional Monte Carlo on the variance paths. Either could close the gap.
- The with-setup measure scales time linearly down to the few hundred paths that a standard error of 0.01 needs. A real pricing has a minimum batch, which only makes the network's payback longer.
- A few Sobol rows on case A have bias z up to 2.6, plausibly from rounding points to 23 bits. None of them was selected.
- Study 1 used one asset, one CPU core and no basket.

## How to reproduce

```sh
cd experiments/heston_basket
uv run pytest                  # 22 tests, need a CUDA GPU
uv run python run.py all       # every stage, both cases, then the tables and figures
uv run python run.py report    # tables and figures from results/heston/raw
```

Study 1 is rerun with `PIN="taskset -c 4" PIN_REF="taskset -c 5" ./scripts/asian_results.sh` from the repository root.

## References

1. Z. El Filali Ech-Chafiq, J. Lelong, A. Reghai. Automatic control variates for option pricing using neural networks. Monte Carlo Methods and Applications 27(2), 2021.
2. G. Bakshi, C. Cao, Z. Chen. Empirical performance of alternative option pricing models. Journal of Finance 52(5), 1997.
3. J. Gatheral. A parsimonious arbitrage-free implied volatility parameterization. Global Derivatives and Risk Management, Madrid, 2004.
4. R. Lord, R. Koekkoek, D. van Dijk. A comparison of biased simulation schemes for stochastic volatility models. Quantitative Finance 10(2), 2010.
