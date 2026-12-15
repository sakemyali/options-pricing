#include "catch_amalgamated.hpp"
#include "engine/asian_pricer.h"
#include "engine/black_scholes.h"
#include "engine/pay_off.h"
#include <cmath>

namespace {
    const engine::MarketData MARKET{100.0, 0.05, 0.20};
    const engine::AsianSpec  MONTHLY{100.0, 1.0, 12};

    double sigmas_from(double estimate, double reference, double se) {
        return std::abs(estimate - reference) / se;
    }
}

TEST_CASE("Asian call with one date is a European call", "[asian]") {
    const engine::AsianSpec spec{100.0, 1.0, 1};
    engine::PayOffCall payoff(100.0);
    engine::Option option(100.0, 1.0, payoff);
    const double bs = engine::black_scholes_call(option, MARKET).price;

    for (auto method : {engine::AsianMethod::plain, engine::AsianMethod::antithetic}) {
        engine::MersenneTwisterGen rng(7);
        const auto mc = engine::price_asian_call(spec, MARKET, {method, 400'000}, rng);
        REQUIRE(sigmas_from(mc.price, bs, mc.standard_error) < 4.0);
    }
}

TEST_CASE("Asian plain and antithetic agree on the monthly call", "[asian]") {
    engine::MersenneTwisterGen rng_plain(11);
    engine::MersenneTwisterGen rng_anti(12);
    const auto plain = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::plain, 400'000}, rng_plain);
    const auto anti = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::antithetic, 400'000}, rng_anti);
    const double se = std::sqrt(plain.standard_error * plain.standard_error
                              + anti.standard_error * anti.standard_error);
    REQUIRE(sigmas_from(plain.price, anti.price, se) < 4.0);
    REQUIRE(anti.path_count == 400'000);
    REQUIRE(anti.standard_error < plain.standard_error);
}

TEST_CASE("Asian pricer is deterministic for a fixed seed", "[asian]") {
    engine::MersenneTwisterGen a(3);
    engine::MersenneTwisterGen b(3);
    const auto first = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::plain, 1000}, a);
    const auto second = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::plain, 1000}, b);
    REQUIRE(first.price == second.price);
    REQUIRE(first.standard_error == second.standard_error);
}
