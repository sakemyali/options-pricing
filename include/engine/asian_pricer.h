#ifndef ENGINE_ASIAN_PRICER_H
#define ENGINE_ASIAN_PRICER_H

#include "engine/asian_option.h"
#include "engine/pricing_result.h"
#include "engine/random_gen.h"
#include <cstddef>
#include <optional>
#include <string_view>

namespace engine {

enum class AsianMethod { plain, antithetic, geometric_payoff, geometric_cv, neural_cv, combined_cv,
                         delta_cv, geometric_delta_cv, antithetic_geometric_cv };

struct AsianRun {
    AsianMethod method;
    std::size_t paths;
    std::size_t pilot_paths = 0;
    const Hedge* hedge = nullptr;
};

PricingResult price_asian_call(const AsianSpec& spec, const MarketData& market,
                               const AsianRun& run, RandomGen& rng);

std::string_view asian_method_name(AsianMethod method);
std::optional<AsianMethod> parse_asian_method(std::string_view name);

}
#endif
