#ifndef ENGINE_ASIAN_OPTION_H
#define ENGINE_ASIAN_OPTION_H

#include "engine/option.h"

namespace engine {

struct AsianSpec {
    double strike;
    double expiry;
    int dates;
};

struct AsianPath {
    double arithmetic_payoff;
};

AsianPath simulate_asian_path(const AsianSpec& spec, const MarketData& market,
                              const double* normals);

}
#endif
