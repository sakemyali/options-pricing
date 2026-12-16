#include "catch_amalgamated.hpp"
#include "engine/asian_pricer.h"
#include "engine/black_scholes.h"
#include "engine/pay_off.h"
#include <cmath>
#include <stdexcept>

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

TEST_CASE("Geometric Asian closed form with one date is Black-Scholes", "[asian][geometric]") {
    const engine::AsianSpec spec{95.0, 0.7, 1};
    const engine::MarketData market{100.0, 0.03, 0.35};
    engine::PayOffCall payoff(95.0);
    engine::Option option(95.0, 0.7, payoff);
    REQUIRE(engine::geometric_asian_call(spec, market)
            == Catch::Approx(engine::black_scholes_call(option, market).price).epsilon(1e-12));
}

TEST_CASE("Geometric Asian closed form matches its own Monte Carlo", "[asian][geometric]") {
    const engine::MarketData hard{100.0, 0.05, 0.50};
    struct Case { engine::AsianSpec spec; engine::MarketData market; };
    const Case cases[] = {
        {MONTHLY, MARKET},
        {{80.0, 1.0, 12}, MARKET},
        {{120.0, 1.0, 52}, MARKET},
        {{100.0, 2.0, 24}, hard},
    };
    std::uint64_t seed = 100;
    for (const Case& c : cases) {
        engine::MersenneTwisterGen rng(seed++);
        const auto mc = engine::price_asian_call(c.spec, c.market,
                                                 {engine::AsianMethod::geometric_payoff, 400'000}, rng);
        REQUIRE(sigmas_from(mc.price, engine::geometric_asian_call(c.spec, c.market), mc.standard_error) < 4.0);
    }
}

TEST_CASE("Geometric control variate agrees with plain and cuts the error", "[asian][geometric]") {
    engine::MersenneTwisterGen rng_plain(21);
    engine::MersenneTwisterGen rng_cv(22);
    const auto plain = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::plain, 400'000}, rng_plain);
    const auto cv = engine::price_asian_call(MONTHLY, MARKET,
                                             {engine::AsianMethod::geometric_cv, 400'000, 10'000}, rng_cv);
    const double se = std::sqrt(plain.standard_error * plain.standard_error
                              + cv.standard_error * cv.standard_error);
    REQUIRE(sigmas_from(plain.price, cv.price, se) < 4.0);
    REQUIRE(cv.standard_error < 0.1 * plain.standard_error);
}

TEST_CASE("Geometric control variate with an empty pilot is plain Monte Carlo", "[asian][geometric]") {
    engine::MersenneTwisterGen a(5);
    engine::MersenneTwisterGen b(5);
    const auto plain = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::plain, 2000}, a);
    const auto cv = engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::geometric_cv, 2000, 0}, b);
    REQUIRE(cv.price == plain.price);
}

TEST_CASE("Every method gives the deterministic price at zero volatility", "[asian][edge]") {
    const engine::MarketData flat{100.0, 0.05, 0.0};
    engine::MersenneTwisterGen rng_plain(1);
    const double exact = engine::price_asian_call(MONTHLY, flat, {engine::AsianMethod::plain, 1000}, rng_plain).price;
    REQUIRE(engine::geometric_asian_call(MONTHLY, flat) > 0.0);
    for (auto method : {engine::AsianMethod::antithetic, engine::AsianMethod::geometric_cv,
                        engine::AsianMethod::delta_cv, engine::AsianMethod::geometric_delta_cv,
                        engine::AsianMethod::antithetic_geometric_cv}) {
        engine::MersenneTwisterGen rng(2);
        const auto mc = engine::price_asian_call(MONTHLY, flat, {method, 2000, 200}, rng);
        REQUIRE(mc.price == Catch::Approx(exact).epsilon(1e-9));
    }
}

TEST_CASE("Asian pricer rejects invalid inputs", "[asian][edge]") {
    engine::MersenneTwisterGen rng(1);
    const engine::AsianRun run{engine::AsianMethod::plain, 1000};
    REQUIRE_THROWS_AS(engine::price_asian_call({100.0, 1.0, 0}, MARKET, run, rng), std::invalid_argument);
    REQUIRE_THROWS_AS(engine::price_asian_call({-1.0, 1.0, 12}, MARKET, run, rng), std::invalid_argument);
    REQUIRE_THROWS_AS(engine::price_asian_call({100.0, 0.0, 12}, MARKET, run, rng), std::invalid_argument);
    REQUIRE_THROWS_AS(engine::price_asian_call(MONTHLY, {100.0, 0.05, -0.2}, run, rng), std::invalid_argument);
    REQUIRE_THROWS_AS(engine::price_asian_call(MONTHLY, MARKET, {engine::AsianMethod::plain, 0}, rng),
                      std::invalid_argument);
}

TEST_CASE("Methods without a control draw no pilot", "[asian]") {
    for (auto method : {engine::AsianMethod::plain, engine::AsianMethod::antithetic}) {
        engine::MersenneTwisterGen a(9);
        engine::MersenneTwisterGen b(9);
        const auto with_pilot = engine::price_asian_call(MONTHLY, MARKET, {method, 2000, 500}, a);
        const auto without = engine::price_asian_call(MONTHLY, MARKET, {method, 2000, 0}, b);
        REQUIRE(with_pilot.price == without.price);
    }
}

TEST_CASE("Antithetic pairs with the geometric control agree and beat the geometric control", "[asian][geometric]") {
    engine::MersenneTwisterGen rng_geo(31);
    engine::MersenneTwisterGen rng_both(32);
    const auto geo = engine::price_asian_call(MONTHLY, MARKET,
                                              {engine::AsianMethod::geometric_cv, 400'000, 10'000}, rng_geo);
    const auto both = engine::price_asian_call(MONTHLY, MARKET,
                                               {engine::AsianMethod::antithetic_geometric_cv, 400'000, 10'000},
                                               rng_both);
    const double se = std::sqrt(geo.standard_error * geo.standard_error
                              + both.standard_error * both.standard_error);
    REQUIRE(sigmas_from(geo.price, both.price, se) < 4.0);
    REQUIRE(both.path_count == 400'000);
}
