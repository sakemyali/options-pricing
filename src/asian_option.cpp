#include "engine/asian_option.h"
#include "engine/hedge.h"
#include "engine/normal_cdf.h"
#include <algorithm>
#include <cmath>

namespace engine {

AsianPath simulate_asian_path(const AsianSpec& spec, const MarketData& market,
                              const double* normals, const Hedge* hedge) {
    const int n = spec.dates;
    const double dt = spec.expiry / n;
    const double drift = (market.rate - 0.5 * market.volatility * market.volatility) * dt;
    const double diffusion = market.volatility * std::sqrt(dt);
    const double step_discount = std::exp(-market.rate * dt);
    const double log_strike = std::log(spec.strike);

    double spot = market.spot;
    double log_spot = std::log(market.spot);
    double discounted = market.spot;
    double sum = 0.0;
    double log_sum = 0.0;
    double gain = 0.0;
    for (int k = 0; k < n; ++k) {
        double ratio = 0.0;
        if (hedge != nullptr) {
            const double log_average = (k == 0) ? log_spot : std::log(sum / k);
            const HedgeState state{k, static_cast<double>(k) / n, log_spot,
                                   log_spot - log_strike, log_average - log_strike, log_sum};
            ratio = hedge->ratio(state);
        }
        const double log_step = drift + diffusion * normals[k];
        const double growth = std::exp(log_step);
        log_spot += log_step;
        spot *= growth;
        const double next_discounted = discounted * growth * step_discount;
        gain += ratio * (next_discounted - discounted);
        discounted = next_discounted;
        sum += spot;
        log_sum += log_spot;
    }

    const double discount = std::exp(-market.rate * spec.expiry);
    AsianPath path;
    path.arithmetic_payoff = discount * std::max(sum / n - spec.strike, 0.0);
    path.geometric_payoff = discount * std::max(std::exp(log_sum / n) - spec.strike, 0.0);
    path.hedge_gain = gain;
    return path;
}

double geometric_asian_call(const AsianSpec& spec, const MarketData& market) {
    const double n = spec.dates;
    const double sigma = market.volatility;
    const double T = spec.expiry;
    const double mean = std::log(market.spot)
                      + (market.rate - 0.5 * sigma * sigma) * T * (n + 1.0) / (2.0 * n);
    const double variance = sigma * sigma * T * (n + 1.0) * (2.0 * n + 1.0) / (6.0 * n * n);
    const double discount = std::exp(-market.rate * T);
    if (variance <= 0.0) {
        return discount * std::max(std::exp(mean) - spec.strike, 0.0);
    }
    const double stdev = std::sqrt(variance);
    const double d1 = (mean - std::log(spec.strike) + variance) / stdev;
    const double d2 = d1 - stdev;
    const double forward = std::exp(mean + 0.5 * variance);
    return discount * (forward * normal_cdf(d1) - spec.strike * normal_cdf(d2));
}

}
