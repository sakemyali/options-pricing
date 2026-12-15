#include "engine/asian_pricer.h"
#include "engine/geometric_delta.h"
#include "engine/statistics_gatherer.h"
#include <array>
#include <stdexcept>
#include <vector>

namespace engine {

namespace {

constexpr int MAX_CONTROLS = 2;

struct Observation {
    double target;
    std::array<double, MAX_CONTROLS> controls;
    int count;
};

struct Pricer {
    const AsianSpec& spec;
    const MarketData& market;
    AsianMethod method;
    double geometric_price;
    const Hedge* hedge;
    std::vector<double> normals;
};

bool uses_network(AsianMethod method) {
    return method == AsianMethod::neural_cv || method == AsianMethod::combined_cv;
}

bool uses_delta(AsianMethod method) {
    return method == AsianMethod::delta_cv || method == AsianMethod::geometric_delta_cv;
}

bool uses_hedge(AsianMethod method) {
    return uses_network(method) || uses_delta(method);
}

bool uses_geometric(AsianMethod method) {
    return method == AsianMethod::geometric_cv || method == AsianMethod::combined_cv
        || method == AsianMethod::geometric_delta_cv;
}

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

Observation observe(Pricer& p, RandomGen& rng) {
    draw_normals(rng, p.normals);
    const AsianPath path = simulate_asian_path(p.spec, p.market, p.normals.data(),
                                               uses_hedge(p.method) ? p.hedge : nullptr);
    Observation obs{path.arithmetic_payoff, {0.0, 0.0}, 0};
    if (p.method == AsianMethod::geometric_payoff) {
        obs.target = path.geometric_payoff;
    }
    if (uses_geometric(p.method)) {
        obs.controls[obs.count++] = path.geometric_payoff - p.geometric_price;
    }
    if (uses_hedge(p.method)) {
        obs.controls[obs.count++] = path.hedge_gain;
    }
    return obs;
}

std::array<double, MAX_CONTROLS> fit_coefficients(const std::vector<Observation>& pilot) {
    std::array<double, MAX_CONTROLS> beta{0.0, 0.0};
    if (pilot.size() < 2 || pilot[0].count == 0) {
        return beta;
    }
    const int m = pilot[0].count;
    const double size = static_cast<double>(pilot.size());
    double mean_y = 0.0;
    std::array<double, MAX_CONTROLS> mean_x{0.0, 0.0};
    for (const Observation& o : pilot) {
        mean_y += o.target / size;
        for (int j = 0; j < m; ++j) {
            mean_x[j] += o.controls[j] / size;
        }
    }
    double sxx[MAX_CONTROLS][MAX_CONTROLS] = {{0.0, 0.0}, {0.0, 0.0}};
    double sxy[MAX_CONTROLS] = {0.0, 0.0};
    for (const Observation& o : pilot) {
        for (int i = 0; i < m; ++i) {
            const double xi = o.controls[i] - mean_x[i];
            sxy[i] += xi * (o.target - mean_y);
            for (int j = 0; j < m; ++j) {
                sxx[i][j] += xi * (o.controls[j] - mean_x[j]);
            }
        }
    }
    if (m == 1) {
        beta[0] = (sxx[0][0] > 0.0) ? sxy[0] / sxx[0][0] : 0.0;
        return beta;
    }
    const double det = sxx[0][0] * sxx[1][1] - sxx[0][1] * sxx[1][0];
    if (det <= 0.0) {
        return beta;
    }
    beta[0] = (sxy[0] * sxx[1][1] - sxy[1] * sxx[0][1]) / det;
    beta[1] = (sxy[1] * sxx[0][0] - sxy[0] * sxx[1][0]) / det;
    return beta;
}

PricingResult price_with_controls(Pricer& p, const AsianRun& run, RandomGen& rng) {
    std::vector<Observation> pilot;
    pilot.reserve(run.pilot_paths);
    for (std::size_t i = 0; i < run.pilot_paths; ++i) {
        pilot.push_back(observe(p, rng));
    }
    const std::array<double, MAX_CONTROLS> beta = fit_coefficients(pilot);

    StatisticsGatherer stats;
    for (std::size_t i = 0; i < run.paths; ++i) {
        const Observation o = observe(p, rng);
        double value = o.target;
        for (int j = 0; j < o.count; ++j) {
            value -= beta[j] * o.controls[j];
        }
        stats.add(value);
    }
    return to_result(stats, run.paths);
}

PricingResult price_antithetic(Pricer& p, std::size_t paths, RandomGen& rng) {
    const std::size_t pairs = paths / 2;
    StatisticsGatherer stats;
    for (std::size_t i = 0; i < pairs; ++i) {
        draw_normals(rng, p.normals);
        const double up = simulate_asian_path(p.spec, p.market, p.normals.data(), nullptr).arithmetic_payoff;
        for (double& z : p.normals) {
            z = -z;
        }
        const double down = simulate_asian_path(p.spec, p.market, p.normals.data(), nullptr).arithmetic_payoff;
        stats.add(0.5 * (up + down));
    }
    return to_result(stats, 2 * pairs);
}

}

PricingResult price_asian_call(const AsianSpec& spec, const MarketData& market,
                               const AsianRun& run, RandomGen& rng) {
    if (uses_network(run.method) && run.hedge == nullptr) {
        throw std::invalid_argument("this Asian method needs a hedge");
    }
    const GeometricDelta delta(spec, market);
    const Hedge* hedge = uses_delta(run.method) ? &delta : run.hedge;
    Pricer p{spec, market, run.method, geometric_asian_call(spec, market), hedge,
             std::vector<double>(spec.dates)};
    if (run.method == AsianMethod::antithetic) {
        return price_antithetic(p, run.paths, rng);
    }
    return price_with_controls(p, run, rng);
}

std::string_view asian_method_name(AsianMethod method) {
    switch (method) {
        case AsianMethod::plain:            return "plain";
        case AsianMethod::antithetic:       return "antithetic";
        case AsianMethod::geometric_payoff: return "geometric_payoff";
        case AsianMethod::geometric_cv:     return "geometric_cv";
        case AsianMethod::neural_cv:        return "neural_cv";
        case AsianMethod::combined_cv:      return "combined_cv";
        case AsianMethod::delta_cv:         return "delta_cv";
        case AsianMethod::geometric_delta_cv: return "geometric_delta_cv";
    }
    return "unknown";
}

std::optional<AsianMethod> parse_asian_method(std::string_view name) {
    for (AsianMethod m : {AsianMethod::plain, AsianMethod::antithetic, AsianMethod::geometric_payoff,
                          AsianMethod::geometric_cv, AsianMethod::neural_cv, AsianMethod::combined_cv,
                          AsianMethod::delta_cv, AsianMethod::geometric_delta_cv}) {
        if (asian_method_name(m) == name) {
            return m;
        }
    }
    return std::nullopt;
}

}
