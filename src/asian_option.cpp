#include "engine/asian_option.h"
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
    for (int k = 0; k < n; ++k) {
        spot *= std::exp(drift + diffusion * normals[k]);
        sum += spot;
    }

    const double discount = std::exp(-market.rate * spec.expiry);
    AsianPath path;
    path.arithmetic_payoff = discount * std::max(sum / n - spec.strike, 0.0);
    return path;
}

}
