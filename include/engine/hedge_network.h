#ifndef ENGINE_HEDGE_NETWORK_H
#define ENGINE_HEDGE_NETWORK_H

#include "engine/hedge.h"
#include <cstddef>
#include <string>
#include <vector>

namespace engine {

struct DenseLayer {
    int inputs;
    int outputs;
    std::vector<double> weights;
    std::vector<double> biases;
};

double fast_tanh(double x);

class HedgeNetwork : public Hedge {
public:
    static constexpr int INPUTS = 3;

    explicit HedgeNetwork(std::vector<DenseLayer> layers);
    static HedgeNetwork load(const std::string& path);

    double evaluate(double time_fraction, double log_moneyness, double log_average_moneyness) const;
    double ratio(const HedgeState& state) const override;
    std::size_t parameter_count() const;
    void use_fast_tanh(bool on);

private:
    std::vector<DenseLayer> layers_;
    bool fast_tanh_ = false;
    mutable std::vector<double> input_;
    mutable std::vector<double> output_;
};

}
#endif
