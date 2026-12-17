# Neural control variates against classical variance reduction for Asian options

A short write-up of two experiments in this repository. It has not been peer reviewed or published.

## Abstract

Can a neural network, used as a control variate, price an arithmetic Asian option more cheaply than the best classical variance reduction? We measure cost as efficiency, 1 / (variance × time). In a one-asset Black-Scholes study, the network lost, reaching 0.41 of the efficiency of antithetic pairs with the geometric control. In a ten-asset Heston study that follows El Filali Ech-Chafiq, Lelong and Reghai [1], a network trained on what the classical controls leave is, once trained, 1.28 times as efficient as the best classical method selected under the rule fixed before either run on a case with strong stochastic volatility (95% interval 1.13 to 1.46), and 1.24 times (1.09 to 1.41) on the paper's parameters. Against classical methods added after seeing the first result, the network does not win by the rule's test on the stochastic volatility case: against a least-squares fit along a hand-picked variance direction plus conditional Monte Carlo on the variance paths, the ratio is 1.06 (0.97 to 1.15) pooled over 2,000 replications. On the paper's case the added methods are less efficient than the fixed grid (0.88, 0.81 to 0.96), and the network stays ahead of the fixed grid on the same seeds (1.17, 1.07 to 1.28). A least-squares fit on the network's own learned directions, also added afterwards, cannot be told apart from the network on the stochastic volatility case (0.99, 0.90 to 1.08) and beats it on the paper's case (1.23, 1.13 to 1.34), so the multilayer perceptron adds nothing measurable over least squares on the same directions, though finding the directions takes training the network. With training time counted the network loses in every comparison, and on its own, without the classical controls, the paper's network loses in both cases. These numbers come from a rerun on a corrected simulation kernel. The first kernel gave 1.90 for the first ratio on the stochastic volatility case and 1.15 against the added methods.

## The question

Network control variates are usually compared with plain Monte Carlo. We ask whether one beats the strongest classical method we can build on the same hardware, and where the line is.

## Models and option

**Study 1** (`results/asian/`): one asset under Black-Scholes, S = K = 100, r = 0.05, 12 equally spaced dates. The base case has σ = 0.2 and T = 1, the hard case σ = 0.5 and T = 3. C++ on one CPU core.

**Study 2** (`results/heston/`): ten assets with equal weights, spot 100, pairwise correlation 0.75, strike 100, r = 0.05 and T = 1. The payoff is the discounted call on the average over 10 dates and all assets. Each variance follows dv = κ(θ − v)dt + ν√v dW, with correlation γ to its own asset and otherwise independent noise, as in the paper. Euler steps on log S with full truncation of the variance [3] keep E[S_t] = S_0 e^{rt} exact, and every method prices this discrete model.

- Case A, the paper's parameters: κ = 2, θ = v0 = 0.04, ν = 0.01, γ = −0.2, 100 steps a year, 2,000 normals per path. The paper's section 5.3 does not give the option, rate, correlation or time grid. We took the option and the correlation from its section 5.1. We assumed r = 0.05, which matches its Black-Scholes basket price. We assumed 100 steps a year because the paper says its Heston inputs are twice its local-volatility inputs, which used 100 steps.
- Case B, strong stochastic volatility: κ = 1.15, θ = v0 = 0.04, ν = 0.39, γ = −0.64, on a finer grid of 250 steps a year and 5,000 normals per path. These values are meant to be the S&P 500 fit of Bakshi, Cao and Chen [2], as `config.json` says, but they have not been checked against that paper or any source that quotes it, so their origin is unverified, and the case is best read as a setting with large vol of vol and strong negative correlation rather than as a calibration. They were committed before any result on case B.

## Methods fixed in advance

Every estimator averages f − β·(c − E[c]), where f is the payoff and the controls c have known means. The coefficients β come from least squares on a pilot sample drawn with pilot seeds, so the estimator is unbiased for any β as long as the control means are exact.

Classical controls:

- `geo`: the geometric average over dates and assets of a Black-Scholes basket driven by the same asset Brownian increments. Its variance at each step is the mean Heston variance θ + (v0 − θ)e^{−κt}. Its log is Gaussian, so a call on it has a closed form.
- `multi`: `geo`, plus geometric calls at 0.9K and 1.1K and the arithmetic averages of the Heston and the Black-Scholes baskets.
- `fit1d`: the ablation. It is the paper's construction with the direction fixed to the geometric control's direction and no network. The fit is a piecewise-linear spline with 24 knots in the standardised log geometric average, and its mean under a normal law has a closed form.
- `multi_fit1d`: both of the above.

Each control set is combined with plain, antithetic and randomized Sobol sampling. Sobol points get a random digital shift per randomization, dimensions ordered by the principal components of the asset Brownian paths, on all dimensions or on the leading 16, 64 or 256 only. Its error comes from independent shifts.

Network (method 2 of [1]): H(Z) = h(WZ), where W has n rows without bias and h is a small multilayer perceptron with SiLU activations. Since WZ is Gaussian with covariance WWᵀ, E[H] is an n-dimensional integral. We compute it on a composite Gauss-Legendre grid over [−7, 7]^n in whitened coordinates. For every trained network, a grid two thirds as fine changes the mean by at most 1.7e-6, against standard errors of 7.4e-5 and above for one pricing of the methods compared in the fixed-grid final and rerun runs. A brute-force mean from 2^24 samples agrees within 2.3 of its standard errors. The network is trained either on the payoff, as in the paper, or on what the best classical controls leave, in which case it is added to them. Sizes run from about 4,000 (case A) or 10,000 (case B) to 8.4 million parameters with 2 directions, and from 1 to 4 directions at width 64. Each network gets 4,000 Adam steps of 8,192 fresh paths.

A shared network takes strike (90 to 110), volatility (0.15 to 0.30) and correlation (0.5 to 0.9) as extra inputs, and is compared at five points with networks retrained at each point.

Paths are simulated in float32, with the arithmetic date sums and the outputs in float64 and the log geometric average formed in float64, on one RTX 6000 Ada GPU in a Linux server (AMD EPYC 9224). One fused Triton kernel generates the normals, four per Philox call, simulates the paths and computes the projections WZ for every method.

## Methods added after the result †

The methods marked † were built after the network's win on case B was known, to test whether a stronger classical method closes the gap, and they are not part of the rule fixed in advance. Because they were chosen with the answer in view, their comparisons are evidence about the claim, not a test fixed before the data, and a reader should weigh them that way. The code is in `heston_basket/posthoc/`, where `author` marks the methods of the fixed grid and `review` the methods added afterwards.

- `var2d` †: `multi_fit1d` plus a basis in two variables, the geometric direction and a variance direction v, the vol Brownian increments weighted by their linearised effect on the date-weighted integrated variance, with the spot-vol correlation splitting the weight between the asset and vol drivers. The basis has Hermite products up to degree 3 and the 9 hinges of the geometric variable times the first two Hermite polynomials of v. Every column has an exact zero mean, because v is orthonormalised against the geometric direction.
- `cond` †: two more controls with exact zero mean, a discrete martingale built from the square roots of the variance path, and the geometric call minus its expectation given all vol drivers. Given the vol drivers the asset increments are Gaussian, so that expectation is a Black-Scholes formula, and this is conditional Monte Carlo on the variance paths.
- `phd3`, `phd5` †: 3 or 5 directions found by principal Hessian directions [4] of the `multi_fit1d` residual on separate seeds, with the same basis.
- `netdirs+basis` †: the trained network's directions, whitened against the geometric direction, with the least-squares basis in place of the multilayer perceptron. It counts on the network side, since it needs a trained network, and its setup includes the training time.

## Protocol and rule

The rule is in `heston_basket/config.json`, committed at 12:11 on the day of the runs, before the first case B job started at 12:46, and not changed afterwards. The method grid and the training budget in `heston_basket/grid.json` were committed at 12:28, after the case A results and before any case B run.

- every configuration is priced 200 times on selection seeds;
- each side's most efficient method is priced again 1,000 times on final seeds;
- "the network wins" if the lower end of the 95% bootstrap interval of the efficiency ratio is above 1.

The ratio is also reported for one pricing at standard error 0.01 including setup time (pilot, Sobol table, training, quadrature). Seeds for each purpose come from disjoint ranges. Timings are synchronised after warm-up, batch size is tuned per method, and no other process used the GPU while timing.

The methods added afterwards follow the same protocol with the same timing, tuning and bootstrap code, on seeds from 1.1e9 to 2.1e9, a range the first runs never used: 200 replications each on selection seeds, then the most efficient added classical method, the fixed grid's best methods on both sides, the added method with the network on top and `netdirs+basis` † priced 1,000 times on final seeds and 1,000 times on rerun seeds, with new pilot and pricing seeds and the same trained network in the rerun. The added methods run on `posthoc/rv/kernel_x.py`, the same kernel with the extra controls.

## Rerun on a corrected kernel

The study was run twice. The first kernel made one normal from each Philox call, which can give four, and it summed the dates and built the log geometric average in float32. After the first results, and after the methods marked † were added, the kernel was changed to draw four normals per Philox call and use all of them, to keep the arithmetic date sums and the outputs in float64, and to form the log geometric average in float64. Every stage was then run again with the same rule, grid, seeds and scripts. `config.json` did not change. Every Heston number in this write-up comes from the rerun, except the first-run numbers quoted in the abstract and below.

The first run is in commit 1a6406f. There the network was 1.90 [1.68, 2.13] times as efficient as the fixed-grid classical method on case B and 1.41 [1.25, 1.60] on case A, and 1.15 [1.05, 1.25] pooled against the best added classical method on case B. Those numbers were seen before the rerun. Over the eight fresh trainings of the case B network the variance gain did not change (2.27 and 2.28 times), but the network's extra time went from 28% to 55% of the time of a classical pricing: the shared simulation went from 13.6 to 7.8 ms, while the network's own part went from 3.8 to 4.3 ms (`posthoc/results/spread_B.log`, here and in commit 1a6406f).

## Results

Fixed grid, as registered:

| case | best classical | best network | ratio, 95% interval | rerun, network retrained | with setup | payback, pricings |
| --- | --- | --- | --- | --- | --- | --- |
| A | antithetic, `multi_fit1d` | antithetic, `multi_fit1d` + residual network, 3 directions, 10,481 parameters | 1.24 [1.09, 1.41] | 1.26 [1.11, 1.43] | 0.00076 | 90,124,852 |
| B | antithetic, `multi_fit1d` | antithetic, `multi_fit1d` + residual network, 4 directions, 24,545 parameters | 1.28 [1.13, 1.46] | 1.47 [1.31, 1.65] | 0.00063 | 1,589,172 |

Each interval is conditional on its own trained network and pilot. Eight fresh trainings of the case B network, each with a new pilot and 1,000 replications per side, gave ratios from 1.34 to 1.64 against the same classical method, with geometric mean 1.47 and a 95% interval of [1.41, 1.53] for the geometric mean over trainings, by a normal approximation over the eight log ratios. That interval is for the mean, not for one new training: four of the eight single ratios lie outside it. The standard deviation of the log ratio across trainings is 0.062, against a mean bootstrap standard error of 0.063 within one run, so the spread is consistent with what the variance estimate from 1,000 replications gives on its own, and training and pilot add nothing that can be measured here. The move from 1.28 on the final seeds to 1.47 on the rerun seeds is a log difference of 0.14, about 1.6 times the 0.062 × √2 expected between two such runs.

Selection seeds, efficiency relative to the best classical method of the fixed grid:

| method | A: variance ratio vs plain | A: efficiency | B: variance ratio vs plain | B: efficiency |
| --- | --- | --- | --- | --- |
| plain | 1 | 0.000075 | 1 | 0.0049 |
| plain, `geo` | 945 | 0.070 | 10.2 | 0.050 |
| plain, `fit1d` (ablation) | 1,359 | 0.085 | 28.4 | 0.13 |
| antithetic, `multi_fit1d` | 16,540 | 1 | 218.3 | 1 |
| Sobol, all dimensions, `multi_fit1d` | 95,120 | 0.24 | 872.7 | 0.16 |
| best payoff network, as in [1], plain sampling | 2,351 | 0.12 | 66.5 | 0.20 |
| best residual network | 38,870 | 1.39 | 400.8 | 1.16 |

Methods added afterwards, selection seeds of the second set of runs, efficiency relative to the same fixed-grid classical method priced on those seeds (`posthoc/results/{A,B}_select.json`):

| method | A: efficiency | B: efficiency |
| --- | --- | --- |
| antithetic, `multi_fit1d` (fixed grid) | 1 | 1 |
| best residual network (fixed grid) | 1.24 | 1.60 |
| antithetic, `cond` † | 0.83 | 0.85 |
| antithetic, `var2d` † | 0.84 | 1.13 |
| antithetic, `var2d` + `cond` † | 0.79 | 1.67 |
| antithetic, `phd3` † | 0.58 | 0.73 |
| antithetic, `var2d` + `phd5` + `cond` † | 0.44 | 0.81 |
| antithetic, `netdirs+basis` † (network side) | 1.23 | 1.43 |

On case B, `var2d` + `cond` † is ahead of the network on these seeds (1.67 against 1.60). The pHd variants † remove less variance than `var2d` + `cond` † on case B and, apart from `phd3` †, cost more time.

Final and rerun seeds, 1,000 replications each, ratios of efficiencies with 95% intervals (`posthoc/results/{A,B}_{final,rerun}.json`, pooled in `posthoc/results/summary.log`). The best added classical method is `var2d` + `cond` † on case B and `var2d` † on case A. These final and rerun seeds are the post-hoc runs' own sets (from 1.4e9 and 1.7e9 in `posthoc/rv_run.py`) and are separate from the study's final and rerun seeds (from 4e8 and 6e8 in `heston_basket/config.json`).

| ratio | B final | B rerun | B pooled | A final | A rerun | A pooled |
| --- | --- | --- | --- | --- | --- | --- |
| network / fixed-grid classical | 1.54 [1.36, 1.74] | 1.30 [1.14, 1.48] | 1.41 [1.30, 1.55] | 1.17 [1.03, 1.33] | 1.18 [1.04, 1.34] | 1.17 [1.07, 1.28] |
| network / best added classical † | 1.10 [0.98, 1.24] | 1.02 [0.90, 1.16] | 1.06 [0.97, 1.15] | 1.44 [1.27, 1.63] | 1.24 [1.09, 1.40] | 1.33 [1.22, 1.46] |
| best added classical † / fixed-grid classical | 1.40 [1.24, 1.58] | 1.27 [1.12, 1.45] | 1.34 [1.22, 1.46] | 0.81 [0.72, 0.92] | 0.95 [0.84, 1.08] | 0.88 [0.81, 0.96] |
| `netdirs+basis` † / network | 0.93 [0.82, 1.05] | 1.04 [0.91, 1.19] | 0.99 [0.90, 1.08] | 1.20 [1.06, 1.35] | 1.26 [1.11, 1.43] | 1.23 [1.13, 1.34] |
| best added classical † + network / best added classical † | 0.90 [0.80, 1.02] | 1.06 [0.94, 1.20] | 0.98 [0.90, 1.06] | 1.34 [1.19, 1.51] | 1.17 [1.04, 1.32] | 1.25 [1.15, 1.36] |

The first row is the fixed-grid comparison again on new seeds with the same network, and its spread from 1.30 to 1.54 shows how far one run of 1,000 replications can move. Against `var2d` + `cond` † on case B, the network's interval includes 1 on the final seeds, the rerun seeds and pooled, so by the rule's test it does not win there. With setup time at a standard error of 0.01 it is 0.0023 on the final seeds. Its paybacks, 5.3 million pricings on the final seeds and 21.5 million on the rerun seeds, are point estimates resting on efficiency gains that are not significant.

![Variance ratio and efficiency against network size, case B](../results/heston/size_B.png)

The figure shows only the width sweep at 2 directions with plain sampling, so no point reaches the classical method, and the selected network, with 4 directions and antithetic sampling (1.16 on selection seeds), is not in it.

On case A, the paper's network removes more variance than the paper reports, 2,351 against 502 times plain. Its cost ratio, though, is 974 against their 1.27: on a GPU, the 538,194 plain paths that reach a standard error of 0.01 take 0.0054 s, while setup, mostly training, takes 5.2 s.

Over the five shared-network points, the shared network reaches 0.34 to 0.88 of the classical efficiency, and per-point networks reach 0.34 to 0.97. Both were trained on the payoff and added to `multi_fit1d`.

Study 1: the best network reached 0.41 of the efficiency of antithetic pairs with the geometric control, the 1,217-parameter one 0.055. It left 2.6 times less variance than the geometric control on the base case, but running it at every date on a CPU cost more than it saved (`results/asian/tables.md`).

## Discussion

The network wins only on top of the classical controls. Alone, it reaches at most 0.19 (case A, with Sobol points) and 0.20 (case B) of their efficiency. The fixed-grid classical controls see the paths through a Black-Scholes proxy, and on case B, with stochastic volatility, they still leave 1/218 of the plain variance. Two closed-form controls aimed at the variance path, `var2d` † and `cond` †, recover most of what the network adds there, 1.34 of the 1.41 pooled, which is about 84% of the gap on a log scale, and what is left, 1.06 [0.97, 1.15] pooled, is not significant. On case A, where volatility is almost constant, the added controls only cost time, and the network keeps 1.17 [1.07, 1.28] pooled against the fixed grid.

What the network contributes is its directions. Least squares on those directions (`netdirs+basis` †) cannot be told apart from the network on case B (0.99 [0.90, 1.08]) and does better on case A (1.23 [1.13, 1.34]), so the multilayer perceptron adds nothing measurable over least squares once the directions are known, and the directions found by principal Hessian directions †, as built here, did not reach the learned ones. More directions helped on case B (efficiency 0.63, 0.66, 1.05 and 1.16 of classical for 1 to 4 directions at width 64), and on case A the gain stopped at three (0.89, 1.16, 1.39 and 1.08). On case B the network adds 62% to the time of a pricing, which is why a 2.1-times variance gain becomes a 1.28-times efficiency gain. The shared kernel takes 7.4 ms for 262,144 antithetic paths on case B, and a probe copy of the first kernel with the generator replaced by a hash takes 2.6 ms (`posthoc/results/profile_B.log`). The probe keeps the first kernel's loop and float32 sums, so the 4.8 ms between them is mostly, but not only, random number generation.

Bigger did not help: past about ten thousand parameters variance falls little and inference cost grows. The 8.4-million-parameter residual network reached 0.04 of classical on case B.

The shared network did not remove the need to retrain.

## Limits

- One option family, one GPU, paths in float32. The Euler discretisation bias is not studied, since every method prices the same discrete model.
- The methods marked † were chosen after the result was known, and only one attempt at a stronger classical side was made, so a better classical method may exist.
- Precision of the control means. The first kernel summed the dates and built the log geometric average in float32, which put the fixed-grid estimator about 1e-5 low on case A, about 3 standard errors of the reference price (commit 1a6406f, `posthoc/results/precision_A.log`). The rerun keeps the arithmetic date sums in float64 and forms the log geometric average in float64, and on the same random numbers the fixed-grid estimator now equals the estimator of the added methods without extras to every printed digit (`posthoc/rv_precision.py`, `posthoc/results/precision_{A,B}.log`). The added `cond` † controls still move the case A estimate by −8.5e-7 (standard error 1.8e-7) on the same paths, so their means are not quite exact. That is about a quarter of the reference standard error and 0.01 of the standard deviation of one pricing, and its cause was not traced. Together with `var2d` † the case A shift is −1.7e-6 (standard error 6.2e-7), but that combination is not compared on case A in the final runs.
- A fixed training budget and no hyperparameter search. The large networks may be undertrained.
- The with-setup measure scales time linearly down to the few dozen (case A) to under two thousand (case B) paths that a standard error of 0.01 needs. A real pricing has a minimum batch, which only makes the network's payback longer. Its value has no interval, because the setup time dominates and every bootstrap resample gives the same value to four digits.
- Every bias z-score in `results/heston/tables.md` is within ±2.8.
- Pilot regressions use plain sampling while pricing is antithetic, on both sides. That is fair, but a pilot on antithetic pair means would fit the estimator actually used.
- Study 1 used one asset, one CPU core and no basket.

## How to reproduce

```sh
cd experiments/heston_basket
uv run pytest                  # 23 tests, need a CUDA GPU
uv run python run.py all       # every stage, both cases, then the tables and figures
uv run python run.py report    # tables and figures from results/heston/raw
```

The methods added afterwards need the trained networks that `run.py all` leaves in `out/models`:

```sh
uv run python posthoc/rv_run.py select --case B   # also --case A
uv run python posthoc/rv_run.py final --case B    # also rerun, and both for case A
uv run python posthoc/rv_summary.py               # pooled intervals, timings, the eight-training interval
uv run python posthoc/rv_spread.py B 8 1000       # eight fresh trainings of the case B network
uv run python posthoc/rv_profile.py B             # kernel time with and without random numbers
uv run python posthoc/rv_precision.py A 8 2000    # fixed-grid against added-methods estimator, also B
uv run python posthoc/rv_check.py                 # added controls against a torch reference, zero means
```

Study 1 is rerun with `PIN="taskset -c 4" PIN_REF="taskset -c 5" ./scripts/asian_results.sh` from the repository root.

## References

1. Z. El Filali Ech-Chafiq, J. Lelong, A. Reghai. Automatic control variates for option pricing using neural networks. Monte Carlo Methods and Applications 27(2), 2021.
2. G. Bakshi, C. Cao, Z. Chen. Empirical performance of alternative option pricing models. Journal of Finance 52(5), 1997. The case B values have not been checked against this paper.
3. R. Lord, R. Koekkoek, D. van Dijk. A comparison of biased simulation schemes for stochastic volatility models. Quantitative Finance 10(2), 2010.
4. K.-C. Li. On principal Hessian directions for data visualization and dimension reduction: another application of Stein's lemma. Journal of the American Statistical Association 87(420), 1992.
