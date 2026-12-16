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
- There are 106 test cases in 21 files. Most use the Hull example above. The finite-difference and implied volatility tests also use a second one, S = 49, K = 50, r = 0.05, σ = 0.20, T = 20/52. The tests pin the first example's call and put prices to a relative 1e-10, check put-call parity, round-trip implied volatility to a relative 1e-8, and require Monte Carlo within 3 standard errors of the closed form at 1M paths.

## Build and run

You need `make` and a C++17 compiler. The engine uses only the standard library. The tests use Catch2, which is in `third_party/`.

```sh
make                          # build/pricing_engine
make test                     # 97 test cases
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

A small neural network did not make the Monte Carlo price of an arithmetic Asian call cheaper than the classical methods: at equal CPU time the best network reached 0.41 times the efficiency of antithetic pairs with the geometric control variate, and 0.56 times that of the geometric control alone.

The `asian` subcommand prices one option with each method and prints the variance ratio and the efficiency (variance ratio times time ratio) against plain Monte Carlo. Every method is unbiased, and the tests check it. The geometric Asian call has a closed form, which makes its payoff a strong classical control. The network control is the profit of a learned hedge, so its mean is zero for any weights. The networks are trained in PyTorch on fresh paths and run in C++ from a text file of weights.

```sh
./build/pricing_engine asian
PIN="taskset -c 4" PIN_REF="taskset -c 5" ./scripts/asian_results.sh
```

The second line reruns every table and both figures in `results/asian/` from scratch. It needs `uv`, and training used a GPU. The numbers below come from one such run on a Linux server (AMD EPYC 9224), with pricing pinned to one core. Each method priced the option 400 times with 10,000 paths and a different seed. The base case is S = K = 100, r = 0.05, σ = 0.2, T = 1 with 12 monthly dates, and the hard case has σ = 0.5 and T = 3.

| method | base: variance ratio | base: efficiency vs antithetic + geometric | hard: variance ratio | hard: efficiency vs antithetic + geometric |
| --- | --- | --- | --- | --- |
| plain | 1 | 0.0006 | 1 | 0.0140 |
| antithetic | 2.0795 | 0.0019 | 1.3201 | 0.0269 |
| geometric_cv | 1280.75 | 0.7440 | 54.219 | 0.6780 |
| antithetic_geometric_cv | 1178.68 | 1 | 54.185 | 1 |
| delta_cv (analytic hedge) | 39.0938 | 0.0092 | 36.021 | 0.1836 |
| geometric_delta_cv | 1284.84 | 0.2982 | 56.898 | 0.2889 |
| neural_cv, 1217 parameters | 38.0132 | 0.0006 | 69.013 | 0.0250 |
| combined_cv, 1217 parameters | 3348.89 | 0.0554 | 321.37 | 0.1162 |
| combined_cv, 41 parameters | 2946.61 | 0.4146 | not trained | not trained |

`combined_cv` is the geometric control plus a network trained on what it leaves. It removes 2.6 times more variance than the geometric control on the base case and 5.9 times more on the hard one. That is something the analytic delta does not give, since `geometric_delta_cv` barely improves on `geometric_cv`. But the network runs once per path and date, and each run costs far more than a simulation step, so the gain is lost at equal time. Training takes 3.7 to 9.4 seconds on the GPU and never pays back against either classical baseline.

The network rows use a rational approximation of tanh (`asian-study --fast-tanh`, error under 1e-4) instead of `std::tanh`. It cuts a 1217-parameter pricing from 165.16 to 101.87 ms on the base case and makes it 1.6 times as efficient, and the variance ratio does not change beyond seed noise. Faster inference could still change the answer, within a limit. If it were free, `combined_cv` would cost what `geometric_cv` costs, so its gain over the geometric control is at most its variance ratio over it, 3348.89 / 1280.75 = 2.6 on the base case and 321.37 / 54.219 = 5.9 on the hard one. Against `antithetic_geometric_cv`, which is 1.34 and 1.47 times as efficient as the geometric control, about 1.9 and 4.0 would be left.

The 95% intervals cover the reference price 92.7% to 98.0% of the time in the base and hard tables, and every bias z-score is within ±2.3. The `±` in `results/asian/tables.md` is seed noise on this one machine, and other hardware can move the timings by more than that.

Batched or SIMD inference was not tried in this study, and neither were basket options, which the Heston study below covers. Each case has its own network, and one that takes strike, volatility and maturity as inputs was not tried here. On parameters the networks were not trained on, the base-case `combined_cv` with `std::tanh` stays between 0.015 and 0.047 of the efficiency of antithetic pairs with the geometric control.

## A ten-asset Heston basket

A second study, following El Filali Ech-Chafiq, Lelong and Reghai (2021), prices an arithmetic Asian call on a ten-asset Heston basket on a GPU. Once trained, a small network added to the classical controls is 1.90 times as efficient (95% interval 1.68 to 2.13) as the best classical method selected under the rule fixed before the run, on a case with strong stochastic volatility, and 1.41 times on the paper's parameters. On the first case that win shrinks against classical methods added after seeing it: with a least-squares fit along a hand-picked variance direction plus conditional Monte Carlo on the variance paths, the network is 1.15 times as efficient (1.05 to 1.25) pooled over 2,000 replications and 1.03 times (0.91 to 1.17) on the final seeds alone, which misses the rule fixed in advance. A least-squares fit on the network's own learned directions, also added afterwards, cannot be told apart from the network on that case (0.94, interval 0.86 to 1.02) and does better on the paper's case (1.26, 1.15 to 1.37), so the gain comes from the directions, not from the multilayer perceptron on top of them, though finding the directions takes training the network. On a kernel that uses all four outputs of each random number call, a change also tested afterwards, the ratio against the fixed grid is 1.45, against 1.84 pooled on the current kernel. With training time counted the network loses. On the first case, against the added classical method, it would pay back after 11.7 million pricings on the final seeds and 1.4 million on the rerun seeds at a standard error of 0.01, but these are point estimates, and on the final seeds the efficiency gain they rest on is not significant. The write-up, with the rule fixed in advance, the methods added afterwards, the kernel changes left open and the limits, is in [experiments/README.md](experiments/README.md).
