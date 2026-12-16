# Neural control variates against classical variance reduction for Asian options

A short write-up of two experiments in this repository. It has not been peer reviewed or published.

## Abstract

Can a neural network, used as a control variate, price an arithmetic Asian option more cheaply than the best classical variance reduction? We measure cost as efficiency, 1 / (variance × time). In a one-asset Black-Scholes study, the network lost, reaching 0.41 of the efficiency of antithetic pairs with the geometric control. In a ten-asset Heston study that follows El Filali Ech-Chafiq, Lelong and Reghai [1], a network trained on what the classical controls leave is, once trained, 1.90 times as efficient as the best classical method selected under the rule fixed before the run on a case with strong stochastic volatility (95% interval 1.68 to 2.13), and 1.41 times (1.25 to 1.60) on the paper's parameters. On the stochastic volatility case that win shrinks against classical methods added after seeing it: against a least-squares fit along a hand-picked variance direction plus conditional Monte Carlo on the variance paths, the network is 1.15 times as efficient (1.05 to 1.25) pooled over 2,000 replications, and 1.03 times (0.91 to 1.17) on the final seeds alone, which misses the rule. A least-squares fit on the network's own learned directions, also added afterwards, cannot be told apart from the network on that case (0.94, 0.86 to 1.02) and beats it on the paper's case (1.26, 1.15 to 1.37), so the gain comes from the learned directions, not from the multilayer perceptron on top of them, though finding the directions takes training the network. On a kernel that uses all four outputs of each random number call, a change also tested afterwards, the ratio against the fixed grid is 1.45 and 1.25, against 1.84 and 1.38 pooled on the current kernel. With training time counted the network loses. On the stochastic volatility case, against the added classical method, it would pay back after 11.7 million pricings on the final seeds and 1.4 million on the rerun seeds at a standard error of 0.01, but these are point estimates, and on the final seeds the efficiency gain they rest on is not significant. On its own, without the classical controls, the paper's network loses in both cases.

## The question

Network control variates are usually compared with plain Monte Carlo. We ask whether one beats the strongest classical method we can build on the same hardware, and where the line is.

## Models and option

**Study 1** (`results/asian/`): one asset under Black-Scholes, S = K = 100, r = 0.05, 12 monthly dates. The base case has σ = 0.2 and T = 1, the hard case σ = 0.5 and T = 3. C++ on one CPU core.

**Study 2** (`results/heston/`): ten assets with equal weights, spot 100, pairwise correlation 0.75, strike 100, r = 0.05 and T = 1. The payoff is the discounted call on the average over 10 dates and all assets. Each variance follows dv = κ(θ − v)dt + ν√v dW, with correlation γ to its own asset and otherwise independent noise, as in the paper. Euler steps on log S with full truncation of the variance [3] keep E[S_t] = S_0 e^{rt} exact, and every method prices this discrete model.

- Case A, the paper's parameters: κ = 2, θ = v0 = 0.04, ν = 0.01, γ = −0.2, 100 steps a year, 2,000 normals per path. The paper's section 5.3 does not give the option, rate, correlation or time grid. We took the option and the correlation from its section 5.1. We assumed r = 0.05, which matches its Black-Scholes basket price. We assumed 100 steps a year because the paper says its Heston inputs are twice its local-volatility inputs, which used 100 steps.
- Case B, strong stochastic volatility: κ = 1.15, θ = v0 = 0.04, ν = 0.39, γ = −0.64, on a finer grid of 250 steps a year and 5,000 normals per path. These values are meant to be the S&P 500 fit of Bakshi, Cao and Chen [2], as `config.json` says, but they have not been checked against that paper or any source that quotes it, so their origin is unverified, and the case is best read as a setting with large vol of vol and strong negative correlation rather than as a calibration. They were committed before any result on case B.

## Methods fixed in advance

Every estimator averages f − β·(c − E[c]), where f is the payoff and the controls c have known means. The coefficients β come from least squares on a pilot sample drawn with pilot seeds, so the estimator is unbiased for any β as long as the control means are exact, which in float32 they are not quite (see Limits).

Classical controls:

- `geo`: the geometric average over dates and assets of a Black-Scholes basket driven by the same asset Brownian increments. Its variance at each step is the mean Heston variance θ + (v0 − θ)e^{−κt}. Its log is Gaussian, so a call on it has a closed form.
- `multi`: `geo`, plus geometric calls at 0.9K and 1.1K and the arithmetic averages of the Heston and the Black-Scholes baskets.
- `fit1d`: the ablation. It is the paper's construction with the direction fixed to the geometric control's direction and no network. The fit is a piecewise-linear spline with 24 knots in the standardised log geometric average, and its mean under a normal law has a closed form.
- `multi_fit1d`: both of the above.

Each control set is combined with plain, antithetic and randomized Sobol sampling. Sobol points get a random digital shift per randomization, dimensions ordered by the principal components of the asset Brownian paths, on all dimensions or on the leading 16, 64 or 256 only. Its error comes from independent shifts.

Network (method 2 of [1]): H(Z) = h(WZ), where W has n rows without bias and h is a small multilayer perceptron with SiLU activations. Since WZ is Gaussian with covariance WWᵀ, E[H] is an n-dimensional integral. We compute it on a composite Gauss-Legendre grid over [−7, 7]^n in whitened coordinates. For every trained network, a grid two thirds as fine changes the mean by at most 1.3e-6, against standard errors of 8.5e-5 and above for one pricing of the methods compared in the fixed-grid final runs. A brute-force mean from 2^24 samples agrees within 2.3 of its standard errors. The network is trained either on the payoff, as in the paper, or on what the best classical controls leave, in which case it is added to them. Sizes run from about 4,000 (case A) or 10,000 (case B) to 8.4 million parameters with 2 directions, and from 1 to 4 directions at width 64. Each network gets 4,000 Adam steps of 8,192 fresh paths.

A shared network takes strike (90 to 110), volatility (0.15 to 0.30) and correlation (0.5 to 0.9) as extra inputs, and is compared at five points with networks retrained at each point.

Everything runs in float32 on one RTX 6000 Ada GPU in a Linux server (AMD EPYC 9224). One fused Triton kernel generates the normals, simulates the paths and computes the projections WZ for every method.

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

The methods added afterwards follow the same protocol with the same timing, tuning and bootstrap code, on seeds from 1.1e9 to 2.1e9, a range the first runs never used: 200 replications each on selection seeds, then the most efficient added classical method, the fixed grid's best methods on both sides, the added method with the network on top and `netdirs+basis` priced 1,000 times on final seeds and 1,000 times on rerun seeds, with new pilot and pricing seeds and the same trained network in the rerun. The added methods run on `posthoc/rv/kernel_x.py`, a copy of the kernel with the extra controls and float64 date sums, so they pay a little time for the float64 sums, which favours the network.

## Results

Fixed grid, as registered:

| case | best classical | best network | ratio, 95% interval | rerun, network retrained | with setup | payback, pricings |
| --- | --- | --- | --- | --- | --- | --- |
| A | antithetic, `multi_fit1d` | antithetic, `multi_fit1d` + residual network, 2 directions, 4,337 parameters | 1.41 [1.25, 1.60] | 1.32 [1.16, 1.49] | 0.068 | 33,563,578 |
| B | antithetic, `multi_fit1d` | antithetic, `multi_fit1d` + residual network, 4 directions, 24,545 parameters | 1.90 [1.68, 2.13] | 1.61 [1.42, 1.83] | 0.026 | 393,336 |

Each interval is conditional on its own trained network and pilot. Eight fresh trainings of the case B network, each with a new pilot and 1,000 replications per side, gave ratios from 1.63 to 1.95 against the same classical method, with geometric mean 1.77 and a 95% interval of [1.68, 1.86] for the geometric mean over trainings, by a normal approximation over the eight log ratios. That interval is for the mean, not for one new training: six of the eight single ratios lie outside it. The standard deviation of the log ratio across trainings is 0.072, against a mean bootstrap standard error of 0.064 within one run, so most of the spread is the variance estimate from 1,000 replications and the rest, about 0.033, is training and pilot, while the timing did not move. The fall from 1.90 to 1.61 is a log difference of 0.16, about 1.6 times the 0.072 × √2 expected between two such runs.

Selection seeds, efficiency relative to the best classical method of the fixed grid:

| method | A: variance ratio vs plain | A: efficiency | B: variance ratio vs plain | B: efficiency |
| --- | --- | --- | --- | --- |
| plain | 1 | 0.00006 | 1 | 0.0078 |
| plain, `geo` | 1,317 | 0.074 | 8.5 | 0.066 |
| plain, `fit1d` (ablation) | 1,612 | 0.085 | 23.3 | 0.18 |
| antithetic, `multi_fit1d` | 19,550 | 1 | 135.7 | 1 |
| Sobol, all dimensions, `multi_fit1d` | 115,000 | 0.40 | 740.2 | 0.36 |
| best payoff network, as in [1], plain sampling | 2,582 | 0.12 | 55.0 | 0.33 |
| best residual network | 39,840 | 1.67 | 369.3 | 2.04 |

Methods added afterwards, selection seeds of the second set of runs, efficiency relative to the same fixed-grid classical method priced on those seeds (`posthoc/results/{A,B}_select.json`):

| method | A: efficiency | B: efficiency |
| --- | --- | --- |
| antithetic, `multi_fit1d` (fixed grid) | 1 | 1 |
| best residual network (fixed grid) | 1.16 | 2.22 |
| antithetic, `cond` † | 0.77 | 1.03 |
| antithetic, `var2d` † | 0.73 | 1.63 |
| antithetic, `var2d` + `cond` † | 0.65 | 1.96 |
| antithetic, `phd3` † | 0.79 | 1.14 |
| antithetic, `var2d` + `phd5` + `cond` † | 0.52 | 1.46 |
| antithetic, `netdirs+basis` † (network side) | 1.33 | 2.33 |

The five-direction pHd variant † removes a little more variance than `var2d` + `cond` † on case B, but evaluating its basis costs more time than the variance saves.

Final and rerun seeds, 1,000 replications each, ratios of efficiencies with 95% intervals (`posthoc/results/{A,B}_{final,rerun}.json`, pooled in `posthoc/results/summary.log`). The best added classical method is `var2d` + `cond` † on case B and `phd3` † on case A.

| ratio | B final | B rerun | B pooled | A final | A rerun | A pooled |
| --- | --- | --- | --- | --- | --- | --- |
| network / fixed-grid classical | 1.60 [1.41, 1.80] | 2.12 [1.87, 2.39] | 1.84 [1.69, 2.01] | 1.36 [1.20, 1.54] | 1.39 [1.23, 1.57] | 1.38 [1.26, 1.51] |
| network / best added classical † | 1.03 [0.91, 1.17] | 1.28 [1.13, 1.45] | 1.15 [1.05, 1.25] | 1.59 [1.40, 1.80] | 1.97 [1.74, 2.24] | 1.77 [1.62, 1.94] |
| best added classical † / fixed-grid classical | 1.55 [1.37, 1.75] | 1.66 [1.47, 1.88] | 1.61 [1.47, 1.76] | 0.86 [0.76, 0.97] | 0.70 [0.62, 0.80] | 0.78 [0.71, 0.85] |
| `netdirs+basis` † / network | 0.98 [0.87, 1.12] | 0.89 [0.79, 1.01] | 0.94 [0.86, 1.02] | 1.40 [1.24, 1.59] | 1.12 [0.99, 1.27] | 1.26 [1.15, 1.37] |
| best added classical † + network / best added classical † | 1.07 [0.94, 1.21] | 1.07 [0.95, 1.22] | 1.07 [0.98, 1.18] | 1.27 [1.12, 1.44] | 1.43 [1.26, 1.62] | 1.35 [1.24, 1.48] |

The first row is the fixed-grid comparison again on new seeds with the same network, and its spread from 1.60 to 2.12 shows how far one run of 1,000 replications can move. With setup time at a standard error of 0.01, the network against `var2d` + `cond` † on case B is 0.0023, and it pays back after 11.7 million pricings on the final seeds or 1.4 million on the rerun seeds, against 393,336 for the fixed grid. These paybacks are point estimates, and on the final seeds the efficiency gain they rest on is not significant. `var2d` + `cond` † itself needs 0.04 s of setup.

As a check added after the result, on a kernel that draws four normals per Philox call and uses all of them (`posthoc/rv/kernel_fast.py`), the antithetic kernel takes 6.6 ms instead of 11.6 ms on case B and 3.0 ms instead of 5.0 ms on case A, and the same network against the fixed-grid classical method falls to 1.45 [1.28, 1.63] on case B and 1.25 [1.11, 1.42] on case A, 1,000 replications each on fresh seeds (`posthoc/results/{A,B}_fast.json`), against 1.84 [1.69, 2.01] and 1.38 [1.26, 1.51] pooled on the current kernel. The added methods were not run on that kernel.

![Variance ratio and efficiency against network size, case B](../results/heston/size_B.png)

The figure shows only the width sweep at 2 directions with plain sampling, so no point reaches the classical method, and the selected network, with 4 directions and antithetic sampling (2.04 on selection seeds), is not in it.

On case A, the paper's network removes more variance than the paper reports, 2,582 against 502 times plain. Its cost ratio, though, is 410 against their 1.27: on a GPU, the 634,000 plain paths that reach a standard error of 0.01 take 0.012 s, while training takes 3.8 s.

Over the five shared-network points, the shared network reaches 0.53 to 1.14 of the classical efficiency, and per-point networks reach 0.63 to 1.32. Both were trained on the payoff and added to `multi_fit1d`.

Study 1: the best network reached 0.41 of the efficiency of antithetic pairs with the geometric control, the 1,217-parameter one 0.055. It removed 2.6 times more variance than the geometric control on the base case, but running it at every date on a CPU cost more than it saved (`results/asian/tables.md`).

## Discussion

The network wins only on top of the classical controls. Alone, it reaches at most 0.31 (case A, with Sobol points) and 0.33 (case B) of their efficiency. The fixed-grid classical controls see the paths through a Black-Scholes proxy, and on case B, with stochastic volatility, they still leave 1/136 of the plain variance. Two closed-form controls aimed at the variance path, `var2d` † and `cond` †, recover most of what the network adds there, 1.61 of the 1.84 pooled, which is about 80% of the gap on a log scale, and what is left, 1.15 pooled, is not significant on the final seeds. On case A, where volatility is almost constant, the added controls only cost time, and the network keeps 1.38 against the fixed grid.

What the network contributes is its directions. Least squares on those directions (`netdirs+basis` †) cannot be told apart from the network on case B (0.94 [0.86, 1.02]) and does better on case A (1.26 [1.15, 1.37]), so the multilayer perceptron is not needed once the directions are known, and the directions found by principal Hessian directions †, as built here, did not reach the learned ones. More directions helped on case B (efficiency 0.91, 1.33, 1.82 and 2.04 of classical for 1 to 4 directions), and on case A the gain stopped at two. On case B the network adds 30% to the time of a pricing, which is why a 2.5-times variance gain becomes a 1.9-times efficiency gain, and that 30% is small partly because the random number generation takes about 80% of the shared kernel's time (11.7 ms against 2.4 ms with the generator replaced by a hash, `posthoc/results/profile_B.log`), which dilutes the network's extra cost: on the faster kernel, tested afterwards, the same network gets 1.45 instead of 1.84 pooled.

Bigger did not help: past about ten thousand parameters variance falls little and inference cost grows. The 8.4-million-parameter residual network reached 0.08 of classical on case B.

The shared network did not remove the need to retrain.

## Limits

- One option family, one GPU, float32. The Euler discretisation bias is not studied, since every method prices the same discrete model.
- The methods marked † were chosen after the result was known, and only one attempt at a stronger classical side was made, so a better classical method may exist.
- Float32 shift in the controls. The kernel accumulates the date sums of the arithmetic averages in float32 and builds the log geometric average in float32, where float32(log 100) is off by 6.4e-8. On the same random numbers, the fixed-grid classical estimator is lower than the same estimator with float64 date sums and output by 1.06e-5 on case A and 8.7e-6 on case B (`posthoc/rv_precision.py`, `posthoc/results/precision_{A,B}.log`). That is 0.1 and 0.01 of the standard deviation of one pricing, so the efficiencies do not change, but on case A it is 3.1 standard errors of the reference price. The bias z-scores cannot show it, because the reference price was computed with the same estimator and carries the same shift. The shift grows with the size of β. The added `cond` † controls raise β on the Black-Scholes arithmetic control, whose float32 date sum is low, so with float32 date sums they moved the case A estimate further. With float64 date sums that extra shift is gone (−4.4e-7, standard error 1.7e-7), and the added methods were run with float64 date sums.
- A fixed training budget and no hyperparameter search. The large networks may be undertrained.
- The with-setup measure scales time linearly down to the few hundred paths that a standard error of 0.01 needs. A real pricing has a minimum batch, which only makes the network's payback longer. Its value has no interval, because the setup time dominates and every bootstrap resample gives the same value to four digits.
- A few case A rows have bias z above 3, two Sobol rows (3.33 for `rqmc_full/m262144/fit1d` and 3.06 for `rqmc_lead/lead256/m262144/none`) and one plain payoff-network row (3.04). None of them was selected, and their cause was not checked: rounding the Sobol points to 23 bits and the float32 shift above are both possible.
- Pilot regressions use plain sampling while pricing is antithetic, on both sides. That is fair, but a pilot on antithetic pair means would fit the estimator actually used.
- Study 1 used one asset, one CPU core and no basket.

Two changes to the kernel are open and are not applied to `heston/kernel.py`, since every number above comes from the current kernel and either change means rerunning every stage: float64 date sums and output, which removes most of the float32 shift, and four normals per Philox call, as in `posthoc/rv/kernel_fast.py`.

## How to reproduce

```sh
cd experiments/heston_basket
uv run pytest                  # 22 tests, need a CUDA GPU
uv run python run.py all       # every stage, both cases, then the tables and figures
uv run python run.py report    # tables and figures from results/heston/raw
```

The methods added afterwards need the trained networks that `run.py all` leaves in `out/models`:

```sh
uv run python posthoc/rv_run.py select --case B   # also --case A
uv run python posthoc/rv_run.py final --case B    # also rerun, and both for case A
uv run python posthoc/rv_summary.py               # pooled intervals, timings, the eight-training interval
uv run python posthoc/rv_spread.py B 8 1000       # eight fresh trainings of the case B network
uv run python posthoc/rv_fast.py B 1000           # four normals per Philox call, also A
uv run python posthoc/rv_profile.py B             # kernel time with and without random numbers
uv run python posthoc/rv_precision.py A 8 2000    # float32 shift, also B
uv run python posthoc/rv_check.py                 # added controls against a torch reference, zero means
```

Study 1 is rerun with `PIN="taskset -c 4" PIN_REF="taskset -c 5" ./scripts/asian_results.sh` from the repository root.

## References

1. Z. El Filali Ech-Chafiq, J. Lelong, A. Reghai. Automatic control variates for option pricing using neural networks. Monte Carlo Methods and Applications 27(2), 2021.
2. G. Bakshi, C. Cao, Z. Chen. Empirical performance of alternative option pricing models. Journal of Finance 52(5), 1997. The case B values have not been checked against this paper.
3. R. Lord, R. Koekkoek, D. van Dijk. A comparison of biased simulation schemes for stochastic volatility models. Quantitative Finance 10(2), 2010.
4. K.-C. Li. On principal Hessian directions for data visualization and dimension reduction: another application of Stein's lemma. Journal of the American Statistical Association 87(420), 1992.
