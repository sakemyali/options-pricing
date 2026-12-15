# options-pricing

A C++17 pricer for European calls and puts under Black-Scholes, with a closed-form price, a Monte Carlo price, Greeks computed three ways and an implied volatility solver.

![Monte Carlo price against path count for 40 seeds, plain and antithetic, closing in on the closed-form price 4.759422](assets/convergence.svg)

Each dot is the price from one run of `pricing_engine convergence --seed k`, for seeds 1 to 40. At every path count the antithetic estimates spread 0.41 to 0.59 times as wide (standard deviation across seeds) as the plain ones.

## Example

With no flags the engine prices the call S = 42, K = 40, r = 0.10, σ = 0.20, T = 0.5 (a worked example from Hull's *Options, Futures, and Other Derivatives*) on 1,000,000 paths, seed 42:

```
$ ./build/pricing_engine price
Black-Scholes European Call (Hull Set 1 default)
------------------------------------------------
BS Price                            4.759422
MC Price                            4.767208
MC SE                              4.970e-03
Delta                               0.779131
Gamma                               0.049963
Vega                                8.813415
Theta                              -4.559092
Rho                                13.982046
$ ./build/pricing_engine iv --market-price 4.76
Recovered sigma                   0.20006553
$ ./build/pricing_engine iv --market-price 50
error: implied volatility solver failed: market price violates no-arbitrage bound
```

Headers and parameter rows are cut from the output above. Theta is per year and Vega is per 1.00 of volatility. Flags such as `--spot 100`, `--vol 0.3`, `--paths 50000` and `--type put` change the inputs, and `--help` lists them all. `convergence` prints plain and antithetic prices at 1K, 10K, 100K, 1M and 10M paths.

## How it works

- Closed form: d1 and d2 as usual, with the normal CDF written as `0.5 * erfc(-x / sqrt(2))`. The five Greeks have their own closed-form functions for calls and puts.
- Monte Carlo samples only the terminal price, `S0 * exp((r - σ²/2)T + σ√T z)`, with drift, diffusion and discount computed once outside the loop. Normals come from Marsaglia's polar method on `mt19937_64`, and the mean and standard error from Welford's one-pass update.
- Antithetic variates are a wrapper around any generator that returns z, then -z, then the next z. The printed standard error treats individual payoffs as independent and ignores the correlation within each pair. So the `anti SE` column in `convergence` reads about the same as the plain one. The variance test runs 40 seeds instead. It requires the variance of the antithetic prices to be under 0.81 times the plain one.
- Finite-difference Greeks take any pricer as a `std::function` and use central differences. The bumps are a relative 1e-4 on spot, 1e-4 on σ and r, and 1e-5 on T. The theta function returns +dV/dT, so callers negate it for the usual sign. On both test fixtures, finite differences over the closed-form price match the closed-form Greeks to a relative 1e-4. The Monte Carlo test reseeds the generator before each evaluation, so bumped and unbumped prices use the same random numbers. At 100K paths and seed 42, delta is then within six times the price's standard error of the closed form.
- Implied volatility first rejects prices outside the no-arbitrage bounds. It then throws if the bracket σ = 1e-6 to 5.0 does not contain the answer, so a price that needs σ above 5 fails too. Each step takes the Newton update σ - (price error) / vega when vega is above 1e-10 and the result stays inside the bracket. Otherwise it bisects. The bracket then shrinks around the root. By default it stops when the price error is under 1e-8 and throws after 50 iterations.
- There are 76 test cases in 18 files. Most use the Hull example above. The finite-difference and implied volatility tests also use a second one, S = 49, K = 50, r = 0.05, σ = 0.20, T = 20/52. The tests pin the first example's call and put prices to a relative 1e-10, check put-call parity, round-trip implied volatility to a relative 1e-8, and require Monte Carlo within 3 standard errors of the closed form at 1M paths.

## Build and run

You need `make` and a C++17 compiler. The engine uses only the standard library. The tests use Catch2, which is in `third_party/`.

```sh
make                          # build/pricing_engine
make test                     # 67 test cases
./build/test_runner "[.]"     # the other 9: slow Monte Carlo checks and benchmarks
./build/pricing_engine --help
./build/pricing_engine price --type put --spot 100 --strike 95 --vol 0.3
make debug                    # rebuild at -O0 -g with AddressSanitizer and UBSan
make clean && make compare-opt  # time 1M Monte Carlo paths at -O0 and at -O2
make clean                    # remove build/
make viz && ./build/pricing_viz
```

`pricing_viz` is a Dear ImGui window with sliders for the five inputs. Its tabs show the Greeks against spot, price and Greek surfaces, the payoff and a Monte Carlo sweep. ImGui, implot and implot3d are in `third_party/`. It also needs GLFW (`brew install glfw` or `apt install libglfw3-dev`) and OpenGL 3.3.

## Asian options and a neural control variate

A small neural network did not price an arithmetic Asian call more cheaply
than the classical geometric control variate: at equal CPU time the geometric
control was 24 times more accurate in variance on the base case and 11 times
on a harder case, even though adding the network to it cut the variance by
another factor of 2.6 and 6.0.

The question was whether a learned control variate can reduce the variance
of the Monte Carlo pricer more cheaply than the classical methods do. An
arithmetic-average Asian call has no closed form; the geometric-average one
does, which gives the strong classical control. Every estimator below is
unbiased, and the tests check it.

| method | what it does |
| --- | --- |
| `plain` | average of discounted payoffs |
| `antithetic` | each path paired with its mirror `-Z` |
| `geometric_cv` | geometric Asian payoff as control, mean from the closed form |
| `delta_cv` | hedging profit of the analytic geometric-Asian delta as control (mean zero) |
| `geometric_delta_cv` | both of the above |
| `neural_cv` | hedging profit of a trained network as control (mean zero for any weights) |
| `combined_cv` | geometric control plus a network trained on what it leaves |

Control coefficients are fitted on a separate pilot sample (10% of the paths,
counted in the time), so they are independent of the pricing paths. The
networks take time, log-moneyness and the log of the running average, are
trained in PyTorch on fresh paths, and run in C++ from a text file of weights
with no ML library.

### Run it

```
make
./build/pricing_engine asian
```

On a Linux server (AMD EPYC 9224), one core:

```
method                     price          SE          ms   var ratio  efficiency
----------------------------------------------------------------------------------
plain                   6.163522   2.697e-02        29.0         1.0         1.0
antithetic              6.128995   1.866e-02        17.8         2.1         3.4
geometric_cv            6.157065   7.518e-04        29.1      1287.0      1279.5
delta_cv                6.156135   4.306e-03        71.5        39.2        15.9
geometric_delta_cv      6.157058   7.511e-04        71.3      1289.5       523.7
neural_cv               6.156283   4.366e-03      1939.4        38.2         0.6
combined_cv             6.156170   4.654e-04      1773.8      3358.9        54.8
```

`var ratio` is the variance reduction at equal paths. `efficiency` also
divides by time, so it is the variance reduction at equal compute, which is
the fair comparison. Flags: `--spot --strike --rate --vol --expiry --dates
--paths --pilot --seed --hedge FILE --residual-hedge FILE`.

### Results

Every table and both figures come from one command, run on the server with
pricing pinned to one core and training on the GPU:

```
PIN="taskset -c 4" PIN_REF="taskset -c 5" ./scripts/asian_results.sh
```

It needs `uv`. It writes `results/asian/tables.md`, `results/asian/efficiency.png`
and `results/asian/generalization.png`. Each method was priced with 10,000
paths from 400 independent seeds; `±` is one standard error across seeds. The
reference price is the geometric control with one billion paths.

Base case, S=100, K=100, r=0.05, sigma=0.2, T=1, 12 monthly dates:

| method | var ratio vs plain | ms per pricing | efficiency vs geometric_cv | 95% coverage |
| --- | --- | --- | --- | --- |
| geometric_cv | 1281.43 ± 3.37 | 2.88 | 1 | 0.938 |
| delta_cv | 39.1145 ± 0.0576 | 7.14 | 0.0123 | 0.965 |
| geometric_delta_cv | 1285.52 ± 3.56 | 7.13 | 0.4057 ± 0.0014 | 0.965 |
| neural_cv | 37.9993 ± 0.0554 | 193.19 | 0.0004 | 0.927 |
| combined_cv | 3341.63 ± 7.02 | 179.03 | 0.0420 ± 0.0001 | 0.958 |

Harder case, sigma=0.5 and T=3, where the geometric control is much weaker:

| method | var ratio vs plain | ms per pricing | efficiency vs geometric_cv | 95% coverage |
| --- | --- | --- | --- | --- |
| geometric_cv | 54.213 ± 0.701 | 2.91 | 1 | 0.945 |
| delta_cv | 36.016 ± 0.250 | 7.21 | 0.2682 ± 0.0038 | 0.955 |
| geometric_delta_cv | 56.891 ± 0.556 | 7.17 | 0.4256 ± 0.0067 | 0.953 |
| neural_cv | 69.189 ± 0.204 | 204.56 | 0.0182 ± 0.0002 | 0.943 |
| combined_cv | 323.80 ± 1.49 | 195.59 | 0.0889 ± 0.0012 | 0.963 |

What the numbers say:

- Learning a hedge on its own adds nothing at the base case. The network's
  variance ratio (38.0) is the analytic delta's (39.1), at 27 times the cost.
  In the harder case it does better than the analytic delta (69.2 against
  36.0).
- Learning the part the geometric control misses does add something. The
  analytic delta adds almost nothing to the geometric control (1285.5 against
  1281.4), while the residual network multiplies its variance reduction by 2.6
  at the base case and by 5.7 over `geometric_delta_cv` in the harder case.
- That gain does not survive the cost. One network evaluation costs far more
  than one simulation step, and there is one per monitoring date. Smaller
  networks close part of the gap: the 21-parameter one reaches 0.409 of the
  geometric control's efficiency, the 1217-parameter one 0.042. None reached 1.
- Training took 3.8 to 7.2 seconds per network on the GPU. Against the
  geometric control it never pays back, at any number of pricings, because each
  pricing costs more.
- The 95% intervals cover the reference 92.7% to 97.0% of the time across the
  24 method and case rows with 400 seeds, and every bias z-score is within
  ±2.3, so the reported standard errors are honest and nothing is biased.

On parameters it was not trained on (sigma from 0.1 to 0.4, K from 80 to
120, T from 0.5 to 2), the base-case residual network still multiplies the
geometric control's variance reduction by 1.36 to 2.90, and coverage stays
between 0.90 and 0.99 with 100 seeds per point. The hedge-only network falls
behind the analytic delta away from its training point, most at K=80 (247
against 1064), because the delta formula adapts to the new parameters and the
network does not. Full tables are in `results/asian/tables.md`.

### Limits

- Inference is scalar C++ with `std::tanh`, one path at a time. Batching paths,
  SIMD or a cheaper activation could make it several times faster. Even with
  free inference the combined method can gain at most its variance ratio over
  the geometric control, 2.6 and 6.0 here, so on the base case the network
  would have to cost less than about 1.6 simulation steps per evaluation.
- The network sees only time, spot and running average, so it has to be
  retrained for each strike, volatility and maturity. A network that also
  takes those as inputs was not tried.
- The analytic hedge is the delta of the geometric option. A delta from an
  approximation of the arithmetic option itself would be a stronger
  non-learned baseline for the residual and was not tried.
- Hedges are rebalanced only on the 12 monitoring dates.
- A basket option was not tried.
- Training time is GPU wall-clock and pricing time is one CPU core, so the
  payback numbers compare different hardware. This does not change "never",
  which comes from the per-pricing cost alone.

