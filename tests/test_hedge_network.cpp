#include "catch_amalgamated.hpp"
#include "engine/asian_pricer.h"
#include "engine/hedge_network.h"
#include "engine/random_gen.h"
#include "engine/statistics_gatherer.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <string>
#include <stdexcept>
#include <vector>

namespace {
    const engine::MarketData MARKET{100.0, 0.05, 0.20};
    const engine::AsianSpec  MONTHLY{100.0, 1.0, 12};

    engine::DenseLayer random_layer(int inputs, int outputs, engine::RandomGen& rng) {
        engine::DenseLayer layer{inputs, outputs, {}, {}};
        for (int i = 0; i < inputs * outputs; ++i) {
            layer.weights.push_back(rng.next_normal());
        }
        for (int i = 0; i < outputs; ++i) {
            layer.biases.push_back(rng.next_normal());
        }
        return layer;
    }

    engine::HedgeNetwork random_network(std::uint64_t seed) {
        engine::MersenneTwisterGen rng(seed);
        return engine::HedgeNetwork({random_layer(3, 16, rng),
                                     random_layer(16, 16, rng),
                                     random_layer(16, 1, rng)});
    }
}

TEST_CASE("C++ hedge network matches the Python forward pass", "[hedge]") {
    const auto net = engine::HedgeNetwork::load("models/asian_base_hedge.txt");
    std::ifstream in("tests/data/asian_base_hedge_reference.txt");
    REQUIRE(in.good());
    int rows = 0;
    double tau, moneyness, average, expected;
    while (in >> tau >> moneyness >> average >> expected) {
        REQUIRE(net.evaluate(tau, moneyness, average) == Catch::Approx(expected).epsilon(1e-12).margin(1e-14));
        ++rows;
    }
    REQUIRE(rows == 32);
}

TEST_CASE("Hedge network rejects bad files and shapes", "[hedge]") {
    REQUIRE_THROWS_AS(engine::HedgeNetwork::load("models/does_not_exist.txt"), std::runtime_error);
    engine::MersenneTwisterGen rng(1);
    REQUIRE_THROWS_AS(engine::HedgeNetwork({random_layer(2, 4, rng), random_layer(4, 1, rng)}),
                      std::invalid_argument);
    REQUIRE_THROWS_AS(engine::HedgeNetwork({random_layer(3, 4, rng), random_layer(4, 2, rng)}),
                      std::invalid_argument);
    REQUIRE(random_network(1).parameter_count() == 3 * 16 + 16 + 16 * 16 + 16 + 16 + 1);
}

TEST_CASE("Hedge gain has mean zero for random untrained weights", "[hedge][unbiased]") {
    for (std::uint64_t seed : {31, 32, 33, 34, 35}) {
        const auto net = random_network(seed);
        engine::MersenneTwisterGen rng(seed + 1000);
        std::vector<double> normals(MONTHLY.dates);
        engine::StatisticsGatherer gain;
        for (int i = 0; i < 200'000; ++i) {
            for (double& z : normals) {
                z = rng.next_normal();
            }
            gain.add(engine::simulate_asian_path(MONTHLY, MARKET, normals.data(), &net).hedge_gain);
        }
        REQUIRE(gain.standard_error() > 0.0);
        REQUIRE(std::abs(gain.mean()) < 4.0 * gain.standard_error());
    }
}

TEST_CASE("Neural control variate with random weights agrees with the geometric one", "[hedge][unbiased]") {
    const auto net = random_network(41);
    engine::MersenneTwisterGen rng_geo(42);
    engine::MersenneTwisterGen rng_nn(43);
    const auto geo = engine::price_asian_call(MONTHLY, MARKET,
                                              {engine::AsianMethod::geometric_cv, 400'000, 10'000}, rng_geo);
    const auto nn = engine::price_asian_call(MONTHLY, MARKET,
                                             {engine::AsianMethod::neural_cv, 200'000, 10'000, &net}, rng_nn);
    const double se = std::sqrt(geo.standard_error * geo.standard_error + nn.standard_error * nn.standard_error);
    REQUIRE(std::abs(geo.price - nn.price) < 4.0 * se);
}

TEST_CASE("Trained neural control variate agrees with the geometric one and beats plain", "[hedge]") {
    const auto net = engine::HedgeNetwork::load("models/asian_base_hedge.txt");
    engine::MersenneTwisterGen rng_geo(52);
    engine::MersenneTwisterGen rng_nn(53);
    engine::MersenneTwisterGen rng_plain(54);
    const auto geo = engine::price_asian_call(MONTHLY, MARKET,
                                              {engine::AsianMethod::geometric_cv, 400'000, 10'000}, rng_geo);
    const auto nn = engine::price_asian_call(MONTHLY, MARKET,
                                             {engine::AsianMethod::neural_cv, 200'000, 10'000, &net}, rng_nn);
    const auto plain = engine::price_asian_call(MONTHLY, MARKET,
                                                {engine::AsianMethod::plain, 200'000}, rng_plain);
    const double se = std::sqrt(geo.standard_error * geo.standard_error + nn.standard_error * nn.standard_error);
    REQUIRE(std::abs(geo.price - nn.price) < 4.0 * se);
    REQUIRE(nn.standard_error < 0.3 * plain.standard_error);
}

TEST_CASE("Neural method without a network is refused", "[hedge]") {
    engine::MersenneTwisterGen rng(1);
    REQUIRE_THROWS_AS(engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::neural_cv, 10, 10}, rng),
                      std::invalid_argument);
}

TEST_CASE("Combined control variate with random weights agrees with the geometric one", "[hedge][unbiased]") {
    const auto net = random_network(61);
    engine::MersenneTwisterGen rng_geo(62);
    engine::MersenneTwisterGen rng_both(63);
    const auto geo = engine::price_asian_call(MONTHLY, MARKET,
                                              {engine::AsianMethod::geometric_cv, 400'000, 10'000}, rng_geo);
    const auto both = engine::price_asian_call(MONTHLY, MARKET,
                                               {engine::AsianMethod::combined_cv, 200'000, 10'000, &net}, rng_both);
    const double se = std::sqrt(geo.standard_error * geo.standard_error + both.standard_error * both.standard_error);
    REQUIRE(std::abs(geo.price - both.price) < 4.0 * se);
    REQUIRE(both.standard_error < 1.05 * geo.standard_error * std::sqrt(2.0));
}

TEST_CASE("Hedge network file with data after the last layer is rejected", "[hedge][edge]") {
    std::ifstream good("models/asian_base_residual_w4d1.txt");
    const std::string text((std::istreambuf_iterator<char>(good)), std::istreambuf_iterator<char>());
    const std::string path = "build/test_trailing_weights.txt";
    std::ofstream(path) << text;
    REQUIRE_NOTHROW(engine::HedgeNetwork::load(path));
    std::ofstream(path) << text << "4 1\n0.5\n";
    REQUIRE_THROWS_AS(engine::HedgeNetwork::load(path), std::runtime_error);
    std::remove(path.c_str());
}

TEST_CASE("Fast tanh stays within 1e-4 of std::tanh", "[hedge]") {
    double worst = 0.0;
    for (int i = -9000; i <= 9000; ++i) {
        const double x = i / 1000.0;
        worst = std::max(worst, std::abs(engine::fast_tanh(x) - std::tanh(x)));
    }
    REQUIRE(worst < 1e-4);
    REQUIRE(engine::fast_tanh(50.0) == 1.0);
    REQUIRE(engine::fast_tanh(-50.0) == -1.0);
}

TEST_CASE("Network controls give the deterministic price at zero volatility", "[hedge][edge]") {
    const engine::MarketData flat{100.0, 0.05, 0.0};
    const auto net = random_network(91);
    engine::MersenneTwisterGen rng_plain(1);
    const double exact = engine::price_asian_call(MONTHLY, flat, {engine::AsianMethod::plain, 1000}, rng_plain).price;
    for (auto method : {engine::AsianMethod::neural_cv, engine::AsianMethod::combined_cv}) {
        engine::MersenneTwisterGen rng(2);
        const auto mc = engine::price_asian_call(MONTHLY, flat, {method, 2000, 200, &net}, rng);
        REQUIRE(mc.price == Catch::Approx(exact).epsilon(1e-9));
    }
}
