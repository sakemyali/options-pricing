#include "engine/asian_pricer.h"
#include "engine/statistics_gatherer.h"
#include <vector>

namespace engine {

namespace {

void draw_normals(RandomGen& rng, std::vector<double>& normals) {
    for (double& z : normals) {
        z = rng.next_normal();
    }
}

PricingResult to_result(const StatisticsGatherer& stats, std::size_t paths) {
    PricingResult result;
    result.price = stats.mean();
    result.standard_error = stats.standard_error();
    result.path_count = static_cast<int>(paths);
    return result;
}

PricingResult price_plain(const AsianSpec& spec, const MarketData& market,
                          std::size_t paths, RandomGen& rng) {
    std::vector<double> normals(spec.dates);
    StatisticsGatherer stats;
    for (std::size_t i = 0; i < paths; ++i) {
        draw_normals(rng, normals);
        stats.add(simulate_asian_path(spec, market, normals.data()).arithmetic_payoff);
    }
    return to_result(stats, paths);
}

PricingResult price_antithetic(const AsianSpec& spec, const MarketData& market,
                               std::size_t paths, RandomGen& rng) {
    std::vector<double> normals(spec.dates);
    const std::size_t pairs = paths / 2;
    StatisticsGatherer stats;
    for (std::size_t i = 0; i < pairs; ++i) {
        draw_normals(rng, normals);
        const double up = simulate_asian_path(spec, market, normals.data()).arithmetic_payoff;
        for (double& z : normals) {
            z = -z;
        }
        const double down = simulate_asian_path(spec, market, normals.data()).arithmetic_payoff;
        stats.add(0.5 * (up + down));
    }
    return to_result(stats, 2 * pairs);
}

}

PricingResult price_asian_call(const AsianSpec& spec, const MarketData& market,
                               const AsianRun& run, RandomGen& rng) {
    if (run.method == AsianMethod::antithetic) {
        return price_antithetic(spec, market, run.paths, rng);
    }
    return price_plain(spec, market, run.paths, rng);
}

std::string_view asian_method_name(AsianMethod method) {
    switch (method) {
        case AsianMethod::plain:      return "plain";
        case AsianMethod::antithetic: return "antithetic";
    }
    return "unknown";
}

}
