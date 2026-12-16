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

## Neural control variates for Asian options

Two experiments ask whether a neural network used as a control variate makes Monte Carlo pricing of an arithmetic Asian call cheaper than the best classical variance reduction. On one asset under Black-Scholes it did not (0.41 of the efficiency of antithetic pairs with the geometric control). On a ten-asset Heston basket, a network added to the best classical controls is 1.90 times as efficient once trained (95% interval 1.68 to 2.13), but its training pays back only after about 393,000 pricings at a standard error of 0.01. The write-up, with the method, the rule fixed in advance and the limits, is in [experiments/README.md](experiments/README.md).
