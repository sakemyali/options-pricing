#include "engine/geometric_delta.h"
#include "engine/normal_cdf.h"
#include <cmath>

namespace engine {

GeometricDelta::GeometricDelta(const AsianSpec& spec, const MarketData& market)
    : dates_(spec.dates), log_strike_(std::log(spec.strike)) {
    const double n = spec.dates;
    const double dt = spec.expiry / n;
    const double sigma = market.volatility;
    for (int k = 0; k < spec.dates; ++k) {
        const double m = n - k;
        drift_.push_back((market.rate - 0.5 * sigma * sigma) * dt * m * (m + 1.0) / (2.0 * n));
        variance_.push_back(sigma * sigma * dt * m * (m + 1.0) * (2.0 * m + 1.0) / (6.0 * n * n));
        discount_.push_back(std::exp(-market.rate * (spec.expiry - k * dt)));
    }
}

double GeometricDelta::ratio(const HedgeState& state) const {
    const int k = state.step;
    const double remaining = static_cast<double>(dates_ - k) / dates_;
    const double mean = state.log_sum / dates_ + remaining * state.log_spot + drift_[k];
    const double variance = variance_[k];
    if (variance <= 0.0) {
        return (mean > log_strike_) ? discount_[k] * std::exp(mean - state.log_spot) * remaining : 0.0;
    }
    const double d1 = (mean - log_strike_ + variance) / std::sqrt(variance);
    return discount_[k] * std::exp(mean + 0.5 * variance - state.log_spot) * normal_cdf(d1) * remaining;
}

}
