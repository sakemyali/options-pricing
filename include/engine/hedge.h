#ifndef ENGINE_HEDGE_H
#define ENGINE_HEDGE_H

namespace engine {

struct HedgeState {
    int step;
    double time_fraction;
    double log_spot;
    double log_moneyness;
    double log_average_moneyness;
    double log_sum;
};

class Hedge {
public:
    virtual ~Hedge() = default;
    virtual double ratio(const HedgeState& state) const = 0;
};

}
#endif
