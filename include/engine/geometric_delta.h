#ifndef ENGINE_GEOMETRIC_DELTA_H
#define ENGINE_GEOMETRIC_DELTA_H

#include "engine/asian_option.h"
#include "engine/hedge.h"
#include <vector>

namespace engine {

class GeometricDelta : public Hedge {
public:
    GeometricDelta(const AsianSpec& spec, const MarketData& market);
    double ratio(const HedgeState& state) const override;

private:
    int dates_;
    double log_strike_;
    std::vector<double> drift_;
    std::vector<double> variance_;
    std::vector<double> discount_;
};

}
#endif
