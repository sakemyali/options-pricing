#ifndef ENGINE_ASIAN_PRICER_H
#define ENGINE_ASIAN_PRICER_H

#include "engine/asian_option.h"
#include "engine/pricing_result.h"
#include "engine/random_gen.h"
#include <cstddef>
#include <string_view>

namespace engine {

enum class AsianMethod { plain, antithetic };

struct AsianRun {
    AsianMethod method;
    std::size_t paths;
};

PricingResult price_asian_call(const AsianSpec& spec, const MarketData& market,
                               const AsianRun& run, RandomGen& rng);

std::string_view asian_method_name(AsianMethod method);

}
#endif
