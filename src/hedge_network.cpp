#include "engine/hedge_network.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <stdexcept>

namespace engine {

namespace {

void check_shapes(const std::vector<DenseLayer>& layers) {
    if (layers.empty()) {
        throw std::invalid_argument("hedge network has no layers");
    }
    int expected = HedgeNetwork::INPUTS;
    for (const DenseLayer& layer : layers) {
        const std::size_t size = static_cast<std::size_t>(layer.inputs) * layer.outputs;
        if (layer.inputs != expected || layer.outputs < 1
            || layer.weights.size() != size
            || layer.biases.size() != static_cast<std::size_t>(layer.outputs)) {
            throw std::invalid_argument("hedge network layer has the wrong shape");
        }
        expected = layer.outputs;
    }
    if (expected != 1) {
        throw std::invalid_argument("hedge network must end with one output");
    }
}

DenseLayer read_layer(std::istream& in) {
    DenseLayer layer{0, 0, {}, {}};
    if (!(in >> layer.inputs >> layer.outputs) || layer.inputs < 1 || layer.outputs < 1) {
        throw std::runtime_error("hedge network file: bad layer header");
    }
    layer.weights.resize(static_cast<std::size_t>(layer.inputs) * layer.outputs);
    layer.biases.resize(layer.outputs);
    for (double& w : layer.weights) {
        in >> w;
    }
    for (double& b : layer.biases) {
        in >> b;
    }
    if (!in) {
        throw std::runtime_error("hedge network file: truncated layer");
    }
    return layer;
}

}

HedgeNetwork::HedgeNetwork(std::vector<DenseLayer> layers)
    : layers_(std::move(layers)) {
    check_shapes(layers_);
}

HedgeNetwork HedgeNetwork::load(const std::string& path) {
    std::ifstream in(path);
    if (!in) {
        throw std::runtime_error("cannot open hedge network file: " + path);
    }
    int count = 0;
    if (!(in >> count) || count < 1) {
        throw std::runtime_error("hedge network file: bad layer count");
    }
    std::vector<DenseLayer> layers;
    for (int i = 0; i < count; ++i) {
        layers.push_back(read_layer(in));
    }
    if (!(in >> std::ws).eof()) {
        throw std::runtime_error("hedge network file: data after the last layer");
    }
    return HedgeNetwork(std::move(layers));
}

double HedgeNetwork::evaluate(double time_fraction, double log_moneyness,
                              double log_average_moneyness) const {
    input_.assign({time_fraction, log_moneyness, log_average_moneyness});
    const std::size_t last = layers_.size() - 1;
    for (std::size_t l = 0; l <= last; ++l) {
        const DenseLayer& layer = layers_[l];
        output_.resize(layer.outputs);
        for (int o = 0; o < layer.outputs; ++o) {
            const double* row = &layer.weights[static_cast<std::size_t>(o) * layer.inputs];
            double sum = layer.biases[o];
            for (int i = 0; i < layer.inputs; ++i) {
                sum += row[i] * input_[i];
            }
            output_[o] = (l == last) ? sum : (fast_tanh_ ? fast_tanh(sum) : std::tanh(sum));
        }
        input_.swap(output_);
    }
    return input_[0];
}

double HedgeNetwork::ratio(const HedgeState& state) const {
    return evaluate(state.time_fraction, state.log_moneyness, state.log_average_moneyness);
}

void HedgeNetwork::use_fast_tanh(bool on) {
    fast_tanh_ = on;
}

double fast_tanh(double x) {
    const double x2 = x * x;
    const double p = x * (135135.0 + x2 * (17325.0 + x2 * (378.0 + x2)));
    const double q = 135135.0 + x2 * (62370.0 + x2 * (3150.0 + 28.0 * x2));
    return std::clamp(p / q, -1.0, 1.0);
}

std::size_t HedgeNetwork::parameter_count() const {
    std::size_t count = 0;
    for (const DenseLayer& layer : layers_) {
        count += layer.weights.size() + layer.biases.size();
    }
    return count;
}

}
