#include "engine/asian_option.h"
#include "engine/normal_cdf.h"
#include <algorithm>
#include <cmath>

namespace engine {

AsianPath simulate_asian_path(const AsianSpec& spec, const MarketData& market,
                              const double* normals) {
    const int n = spec.dates;
    const double dt = spec.expiry / n;
    const double drift = (market.rate - 0.5 * market.volatility * market.volatility) * dt;
    const double diffusion = market.volatility * std::sqrt(dt);

    double spot = market.spot;
    double sum = 0.0;
    double log_sum = 0.0;
    for (int k = 0; k < n; ++k) {
        spot *= std::exp(drift + diffusion * normals[k]);
        sum += spot;
        log_sum += std::log(spot);
    }

    const double discount = std::exp(-market.rate * spec.expiry);
    AsianPath path;
    path.arithmetic_payoff = discount * std::max(sum / n - spec.strike, 0.0);
    path.geometric_payoff = discount * std::max(std::exp(log_sum / n) - spec.strike, 0.0);
    return path;
}

double geometric_asian_call(const AsianSpec& spec, const MarketData& market) {
    const double n = spec.dates;
    const double sigma = market.volatility;
    const double T = spec.expiry;
    const double mean = std::log(market.spot)
                      + (market.rate - 0.5 * sigma * sigma) * T * (n + 1.0) / (2.0 * n);
    const double variance = sigma * sigma * T * (n + 1.0) * (2.0 * n + 1.0) / (6.0 * n * n);
    const double stdev = std::sqrt(variance);
    const double d1 = (mean - std::log(spec.strike) + variance) / stdev;
    const double d2 = d1 - stdev;
    const double forward = std::exp(mean + 0.5 * variance);
    return std::exp(-market.rate * T) * (forward * normal_cdf(d1) - spec.strike * normal_cdf(d2));
}

}
