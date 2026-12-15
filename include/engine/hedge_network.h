#ifndef ENGINE_HEDGE_NETWORK_H
#define ENGINE_HEDGE_NETWORK_H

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

class HedgeNetwork {
public:
    static constexpr int INPUTS = 3;

    explicit HedgeNetwork(std::vector<DenseLayer> layers);
    static HedgeNetwork load(const std::string& path);

    double evaluate(double time_fraction, double log_moneyness, double log_average_moneyness) const;
    std::size_t parameter_count() const;

private:
    std::vector<DenseLayer> layers_;
    mutable std::vector<double> input_;
    mutable std::vector<double> output_;
};

}
#endif
