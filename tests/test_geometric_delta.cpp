#include "catch_amalgamated.hpp"
#include "engine/analytical_greeks.h"
#include "engine/asian_pricer.h"
#include "engine/geometric_delta.h"
#include "engine/pay_off.h"
#include "engine/random_gen.h"
#include "engine/statistics_gatherer.h"
#include <cmath>
#include <vector>

namespace {
    const engine::MarketData MARKET{100.0, 0.05, 0.20};
    const engine::AsianSpec  MONTHLY{100.0, 1.0, 12};

    engine::HedgeState start_state(const engine::AsianSpec& spec, double spot) {
        const double log_spot = std::log(spot);
        const double log_moneyness = log_spot - std::log(spec.strike);
        return {0, 0.0, log_spot, log_moneyness, log_moneyness, 0.0};
    }

    struct HedgeStats {
        engine::StatisticsGatherer gain;
        engine::StatisticsGatherer payoff;
        engine::StatisticsGatherer hedged;
    };

    HedgeStats run_hedge(const engine::Hedge& hedge, int paths, std::uint64_t seed) {
        engine::MersenneTwisterGen rng(seed);
        std::vector<double> normals(MONTHLY.dates);
        HedgeStats stats;
        for (int i = 0; i < paths; ++i) {
            for (double& z : normals) {
                z = rng.next_normal();
            }
            const auto path = engine::simulate_asian_path(MONTHLY, MARKET, normals.data(), &hedge);
            stats.gain.add(path.hedge_gain);
            stats.payoff.add(path.geometric_payoff);
            stats.hedged.add(path.geometric_payoff - path.hedge_gain);
        }
        return stats;
    }
}

TEST_CASE("Geometric delta with one date is the Black-Scholes delta", "[delta]") {
    const engine::AsianSpec spec{95.0, 0.7, 1};
    const engine::MarketData market{100.0, 0.03, 0.35};
    engine::PayOffCall payoff(95.0);
    engine::Option option(95.0, 0.7, payoff);
    const engine::GeometricDelta delta(spec, market);
    REQUIRE(delta.ratio(start_state(spec, 100.0))
            == Catch::Approx(engine::analytical_delta_call(option, market)).epsilon(1e-12));
}

TEST_CASE("Geometric delta at the start matches a bump of the closed form", "[delta]") {
    for (double strike : {80.0, 100.0, 120.0}) {
        const engine::AsianSpec spec{strike, 1.0, 12};
        const engine::GeometricDelta delta(spec, MARKET);
        const double h = 1e-3;
        const engine::MarketData up{MARKET.spot + h, MARKET.rate, MARKET.volatility};
        const engine::MarketData down{MARKET.spot - h, MARKET.rate, MARKET.volatility};
        const double bumped = (engine::geometric_asian_call(spec, up)
                             - engine::geometric_asian_call(spec, down)) / (2.0 * h);
        REQUIRE(delta.ratio(start_state(spec, MARKET.spot)) == Catch::Approx(bumped).epsilon(1e-6));
    }
}

TEST_CASE("Geometric delta hedges most of the geometric payoff", "[delta]") {
    const engine::GeometricDelta delta(MONTHLY, MARKET);
    const HedgeStats stats = run_hedge(delta, 100'000, 71);
    const double payoff_sd = stats.payoff.standard_error();
    const double hedged_sd = stats.hedged.standard_error();
    REQUIRE(hedged_sd * hedged_sd < 0.1 * payoff_sd * payoff_sd);
    REQUIRE(std::abs(stats.hedged.mean() - engine::geometric_asian_call(MONTHLY, MARKET))
            < 4.0 * stats.hedged.standard_error());
}

TEST_CASE("Geometric delta hedge gain has mean zero", "[delta][unbiased]") {
    const engine::GeometricDelta delta(MONTHLY, MARKET);
    const HedgeStats stats = run_hedge(delta, 200'000, 72);
    REQUIRE(std::abs(stats.gain.mean()) < 4.0 * stats.gain.standard_error());
}

TEST_CASE("Delta control variates agree with the geometric one", "[delta][unbiased]") {
    engine::MersenneTwisterGen rng_geo(81);
    const auto geo = engine::price_asian_call(MONTHLY, MARKET,
                                              {engine::AsianMethod::geometric_cv, 400'000, 10'000}, rng_geo);
    std::uint64_t seed = 82;
    for (auto method : {engine::AsianMethod::delta_cv, engine::AsianMethod::geometric_delta_cv}) {
        engine::MersenneTwisterGen rng(seed++);
        const auto mc = engine::price_asian_call(MONTHLY, MARKET, {method, 200'000, 10'000}, rng);
        const double se = std::sqrt(geo.standard_error * geo.standard_error
                                  + mc.standard_error * mc.standard_error);
        REQUIRE(std::abs(geo.price - mc.price) < 4.0 * se);
    }
}
