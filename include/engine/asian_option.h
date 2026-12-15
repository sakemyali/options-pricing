#ifndef ENGINE_ASIAN_OPTION_H
#define ENGINE_ASIAN_OPTION_H

#include "engine/option.h"

namespace engine {

class Hedge;

struct AsianSpec {
    double strike;
    double expiry;
    int dates;
};

struct AsianPath {
    double arithmetic_payoff;
    double geometric_payoff;
    double hedge_gain;
};

AsianPath simulate_asian_path(const AsianSpec& spec, const MarketData& market,
                              const double* normals, const Hedge* hedge);

double geometric_asian_call(const AsianSpec& spec, const MarketData& market);

}
#endif
