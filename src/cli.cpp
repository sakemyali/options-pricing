#include "engine/cli.h"
#include "engine/asian_pricer.h"
#include "engine/hedge_network.h"
#include "engine/black_scholes.h"
#include "engine/analytical_greeks.h"
#include "engine/implied_volatility.h"
#include "engine/monte_carlo_pricer.h"
#include "engine/random_gen.h"
#include "engine/option.h"
#include "engine/pay_off.h"
#include "engine/pricing_result.h"
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <iomanip>
#include <optional>
#include <ostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace {
    constexpr double K_HULL = 40.0, T_HULL = 0.5, S_HULL = 42.0, R_HULL = 0.10, SIGMA_HULL = 0.20;
    constexpr std::uint64_t SEED_DEFAULT = 42;
    constexpr std::size_t   PATHS_DEFAULT = 1'000'000;

    std::optional<std::string_view> get_flag_value(int argc, char** argv, std::string_view name) {
        for (int i = 1; i + 1 < argc; ++i) {
            if (name == argv[i]) {
                return std::string_view{argv[i + 1]};
            }
        }
        return std::nullopt;
    }

    std::optional<double> get_flag_double(int argc, char** argv, std::string_view name) {
        auto v = get_flag_value(argc, argv, name);
        if (!v) return std::nullopt;
        try {
            return std::stod(std::string{*v});
        } catch (...) {
            return std::nullopt;
        }
    }

    std::optional<std::uint64_t> get_flag_uint64(int argc, char** argv, std::string_view name) {
        auto v = get_flag_value(argc, argv, name);
        if (!v) return std::nullopt;
        try {
            return static_cast<std::uint64_t>(std::stoull(std::string{*v}));
        } catch (...) {
            return std::nullopt;
        }
    }

    bool has_flag(int argc, char** argv, std::string_view name) {
        for (int i = 1; i < argc; ++i) {
            if (name == argv[i]) return true;
        }
        return false;
    }

    bool is_put_requested(int argc, char** argv) {
        if (has_flag(argc, argv, "--put")) return true;
        auto t = get_flag_value(argc, argv, "--type");
        return t && (*t == "put" || *t == "Put" || *t == "PUT");
    }

    struct Fixture {
        double S, K, T, r, sigma;
        std::uint64_t seed;
        std::size_t paths;
        bool is_put;
    };

    constexpr Fixture HULL_FIXTURE{S_HULL, K_HULL, T_HULL, R_HULL, SIGMA_HULL, SEED_DEFAULT, PATHS_DEFAULT, false};
    constexpr Fixture ASIAN_FIXTURE{100.0, 100.0, 1.0, 0.05, 0.20, SEED_DEFAULT, 100'000, false};

    Fixture parse_fixture(int argc, char** argv, Fixture f = HULL_FIXTURE) {
        if (auto v = get_flag_double(argc, argv, "--S"))      f.S = *v;
        if (auto v = get_flag_double(argc, argv, "--spot"))   f.S = *v;
        if (auto v = get_flag_double(argc, argv, "--K"))      f.K = *v;
        if (auto v = get_flag_double(argc, argv, "--strike")) f.K = *v;
        if (auto v = get_flag_double(argc, argv, "--T"))      f.T = *v;
        if (auto v = get_flag_double(argc, argv, "--expiry")) f.T = *v;
        if (auto v = get_flag_double(argc, argv, "--r"))      f.r = *v;
        if (auto v = get_flag_double(argc, argv, "--rate"))   f.r = *v;
        if (auto v = get_flag_double(argc, argv, "--sigma"))  f.sigma = *v;
        if (auto v = get_flag_double(argc, argv, "--vol"))    f.sigma = *v;
        if (auto v = get_flag_uint64(argc, argv, "--seed"))   f.seed = *v;
        if (auto v = get_flag_uint64(argc, argv, "--paths"))  f.paths = static_cast<std::size_t>(*v);
        f.is_put = is_put_requested(argc, argv);
        return f;
    }

    engine::Option build_option(const Fixture& f) {
        if (f.is_put) {
            engine::PayOffPut po(f.K);
            return engine::Option(f.K, f.T, po);
        }
        engine::PayOffCall po(f.K);
        return engine::Option(f.K, f.T, po);
    }

    constexpr std::uint64_t MAX_DATES = 100'000;

    struct AsianSetup {
        engine::AsianSpec spec;
        engine::MarketData market;
        std::uint64_t seed;
        std::size_t paths;
        std::size_t pilot;
    };

    AsianSetup parse_asian(int argc, char** argv) {
        const Fixture f = parse_fixture(argc, argv, ASIAN_FIXTURE);
        const std::uint64_t dates_flag = get_flag_uint64(argc, argv, "--dates").value_or(12);
        if (dates_flag < 1 || dates_flag > MAX_DATES) {
            throw std::invalid_argument("--dates must be between 1 and 100000");
        }
        const int dates = static_cast<int>(dates_flag);
        const std::size_t pilot = get_flag_uint64(argc, argv, "--pilot").value_or(f.paths / 10);
        return {{f.K, f.T, dates}, {f.S, f.r, f.sigma}, f.seed, f.paths, pilot};
    }

    struct TimedResult {
        engine::PricingResult result;
        double seconds;
    };

    TimedResult time_asian(const AsianSetup& a, engine::AsianMethod method,
                           const engine::Hedge* hedge, std::uint64_t seed) {
        engine::MersenneTwisterGen rng(seed);
        const engine::AsianRun run{method, a.paths, a.pilot, hedge};
        const auto t0 = std::chrono::steady_clock::now();
        const auto result = engine::price_asian_call(a.spec, a.market, run, rng);
        const auto t1 = std::chrono::steady_clock::now();
        return {result, std::chrono::duration<double>(t1 - t0).count()};
    }

    std::optional<engine::HedgeNetwork> load_hedge(std::ostream& out, std::string_view path) {
        try {
            return engine::HedgeNetwork::load(std::string{path});
        } catch (const std::exception& e) {
            out << "note: " << e.what() << "\n";
            return std::nullopt;
        }
    }

    void print_asian_row(std::ostream& out, engine::AsianMethod method,
                         const TimedResult& r, const TimedResult& plain) {
        const double variance_ratio = std::pow(plain.result.standard_error / r.result.standard_error, 2);
        const double efficiency = variance_ratio * plain.seconds / r.seconds;
        out << std::left  << std::setw(24) << engine::asian_method_name(method)
            << std::right << std::setw(12) << std::fixed << std::setprecision(6) << r.result.price
            << std::right << std::setw(12) << std::scientific << std::setprecision(3) << r.result.standard_error
            << std::right << std::setw(12) << std::fixed << std::setprecision(1) << r.seconds * 1000.0
            << std::right << std::setw(12) << std::fixed << std::setprecision(1) << variance_ratio
            << std::right << std::setw(12) << std::fixed << std::setprecision(1) << efficiency << "\n";
    }
}

int engine::cli::run_price(std::ostream& out, int argc, char** argv) {
    const Fixture f = parse_fixture(argc, argv);
    engine::Option       option = build_option(f);
    engine::MarketData   market{f.S, f.r, f.sigma};

    engine::PricingResult bs = f.is_put
        ? engine::black_scholes_put_with_greeks(option, market)
        : engine::black_scholes_call_with_greeks(option, market);

    engine::MersenneTwisterGen rng(f.seed);
    engine::MonteCarloPricer   mcp(rng, f.paths);
    engine::PricingResult mc = mcp.price(option, market);

    out << "Black-Scholes European " << (f.is_put ? "Put" : "Call")
        << " (Hull Set 1 default)\n";
    out << "------------------------------------------------\n";
    out << std::left  << std::setw(24) << "Parameter"
        << std::right << std::setw(20) << "Value" << "\n";
    out << "------------------------------------------------\n";
    out << std::fixed << std::setprecision(6);
    out << std::left << std::setw(24) << "Spot (S)"      << std::right << std::setw(20) << f.S    << "\n";
    out << std::left << std::setw(24) << "Strike (K)"    << std::right << std::setw(20) << f.K    << "\n";
    out << std::left << std::setw(24) << "Rate (r)"      << std::right << std::setw(20) << f.r    << "\n";
    out << std::left << std::setw(24) << "Vol (sigma)"   << std::right << std::setw(20) << f.sigma<< "\n";
    out << std::left << std::setw(24) << "Expiry (T)"    << std::right << std::setw(20) << f.T    << "\n";
    out << "------------------------------------------------\n";
    out << std::left << std::setw(24) << "BS Price"      << std::right << std::setw(20) << bs.price << "\n";
    out << std::left << std::setw(24) << "MC Price"      << std::right << std::setw(20) << mc.price << "\n";
    out << std::left << std::setw(24) << "MC SE";
    out << std::right << std::setw(20) << std::scientific << std::setprecision(3) << mc.standard_error << "\n";
    out << std::fixed << std::setprecision(6);
    if (bs.greeks.has_value()) {
        const auto& g = *bs.greeks;
        out << std::left << std::setw(24) << "Delta"     << std::right << std::setw(20) << g.delta << "\n";
        out << std::left << std::setw(24) << "Gamma"     << std::right << std::setw(20) << g.gamma << "\n";
        out << std::left << std::setw(24) << "Vega"      << std::right << std::setw(20) << g.vega  << "\n";
        out << std::left << std::setw(24) << "Theta"     << std::right << std::setw(20) << g.theta << "\n";
        out << std::left << std::setw(24) << "Rho"       << std::right << std::setw(20) << g.rho   << "\n";
    }
    return 0;
}

int engine::cli::run_convergence(std::ostream& out, int argc, char** argv) {
    const Fixture f = parse_fixture(argc, argv);
    engine::Option     option = build_option(f);
    engine::MarketData market{f.S, f.r, f.sigma};

    const double bs_price = f.is_put
        ? engine::black_scholes_put(option, market).price
        : engine::black_scholes_call(option, market).price;

    out << "Convergence demo (" << (f.is_put ? "Put" : "Call")
        << ", Hull Set 1, seed=" << f.seed << ")\n";
    out << "------------------------------------------------------------------------------\n";
    out << std::left  << std::setw(12) << "N"
        << std::right << std::setw(14) << "plain price"
        << std::right << std::setw(14) << "plain SE"
        << std::right << std::setw(14) << "anti price"
        << std::right << std::setw(14) << "anti SE"
        << std::right << std::setw(14) << "|MC-BS|" << "\n";
    out << "------------------------------------------------------------------------------\n";
    const std::vector<std::size_t> Ns = {1'000, 10'000, 100'000, 1'000'000, 10'000'000};
    for (std::size_t N : Ns) {
        engine::MersenneTwisterGen rng_plain(f.seed);
        engine::MonteCarloPricer pricer_plain(rng_plain, N);
        const auto plain = pricer_plain.price(option, market);

        engine::MersenneTwisterGen rng_base_anti(f.seed);
        engine::AntitheticGen      anti(rng_base_anti);
        engine::MonteCarloPricer pricer_anti(anti, N);
        const auto a = pricer_anti.price(option, market);

        out << std::left  << std::setw(12) << N
            << std::right << std::setw(14) << std::fixed << std::setprecision(6) << plain.price
            << std::right << std::setw(14) << std::scientific << std::setprecision(3) << plain.standard_error
            << std::right << std::setw(14) << std::fixed << std::setprecision(6) << a.price
            << std::right << std::setw(14) << std::scientific << std::setprecision(3) << a.standard_error
            << std::right << std::setw(14) << std::scientific << std::setprecision(3) << std::abs(plain.price - bs_price)
            << "\n";
    }
    out << "------------------------------------------------------------------------------\n";
    out << "BS analytical price: " << std::fixed << std::setprecision(6) << bs_price << "\n";
    return 0;
}

int engine::cli::run_iv(std::ostream& out, std::ostream& err, int argc, char** argv) {
    const Fixture f = parse_fixture(argc, argv);
    const auto market_price_opt = get_flag_double(argc, argv, "--market-price");
    if (!market_price_opt) {
        err << "error: iv requires --market-price <number>\n";
        return 2;
    }
    const double market_price = *market_price_opt;
    const double sigma_init = get_flag_double(argc, argv, "--sigma-init").value_or(0.20);

    engine::Option option = build_option(f);
    engine::MarketData market{f.S, f.r, 0.0};

    try {
        const double iv = engine::implied_volatility(option, market, market_price, sigma_init);
        out << "Implied volatility (round-trip)\n";
        out << "------------------------------------------------\n";
        out << std::fixed << std::setprecision(8);
        out << std::left << std::setw(24) << "Market price"      << std::right << std::setw(20) << market_price << "\n";
        out << std::left << std::setw(24) << "Initial guess"     << std::right << std::setw(20) << sigma_init << "\n";
        out << std::left << std::setw(24) << "Recovered sigma"   << std::right << std::setw(20) << iv << "\n";
        return 0;
    } catch (const std::runtime_error& e) {
        err << "error: implied volatility solver failed: " << e.what() << "\n";
        return 3;
    }
}

int engine::cli::run_compare_opt_internal(std::ostream& out, int argc, char** argv) {
    const Fixture f = parse_fixture(argc, argv);
    const std::string label = std::string{
        get_flag_value(argc, argv, "--label").value_or(std::string_view{"unspecified"})
    };

    engine::PayOffCall po(f.K);
    engine::Option option(f.K, f.T, po);
    engine::MarketData market{f.S, f.r, f.sigma};

    engine::MersenneTwisterGen rng(f.seed);
    engine::MonteCarloPricer pricer(rng, f.paths);

    const auto t0 = std::chrono::steady_clock::now();
    const auto result = pricer.price(option, market);
    const auto t1 = std::chrono::steady_clock::now();

    volatile double sink = result.price;
    (void)sink;

    const double elapsed_s    = std::chrono::duration<double>(t1 - t0).count();
    const double sims_per_sec = static_cast<double>(f.paths) / elapsed_s;
    const double m_sims_per_sec = sims_per_sec / 1.0e6;

    out << "[" << label << "] paths=" << f.paths
        << " elapsed=" << std::fixed << std::setprecision(3) << (elapsed_s * 1000.0) << " ms"
        << " throughput=" << std::fixed << std::setprecision(3) << m_sims_per_sec << " M sims/sec"
        << "\n";
    return 0;
}

namespace {

int print_asian(std::ostream& out, int argc, char** argv) {
    const AsianSetup a = parse_asian(argc, argv);
    const auto hedge = load_hedge(out, get_flag_value(argc, argv, "--hedge")
                                       .value_or("models/asian_base_hedge.txt"));
    const auto residual = load_hedge(out, get_flag_value(argc, argv, "--residual-hedge")
                                          .value_or("models/asian_base_residual.txt"));

    out << "Arithmetic Asian Call, " << a.spec.dates << " dates\n";
    out << "------------------------------------------------\n";
    out << std::left  << std::setw(24) << "Parameter"
        << std::right << std::setw(20) << "Value" << "\n";
    out << "------------------------------------------------\n";
    out << std::fixed << std::setprecision(6);
    out << std::left << std::setw(24) << "Spot (S)"    << std::right << std::setw(20) << a.market.spot       << "\n";
    out << std::left << std::setw(24) << "Strike (K)"  << std::right << std::setw(20) << a.spec.strike       << "\n";
    out << std::left << std::setw(24) << "Rate (r)"    << std::right << std::setw(20) << a.market.rate       << "\n";
    out << std::left << std::setw(24) << "Vol (sigma)" << std::right << std::setw(20) << a.market.volatility << "\n";
    out << std::left << std::setw(24) << "Expiry (T)"  << std::right << std::setw(20) << a.spec.expiry       << "\n";
    out << std::left << std::setw(24) << "Paths"       << std::right << std::setw(20) << a.paths             << "\n";
    out << std::left << std::setw(24) << "Pilot paths" << std::right << std::setw(20) << a.pilot             << "\n";
    out << std::left << std::setw(24) << "Geometric closed form"
        << std::right << std::setw(20) << engine::geometric_asian_call(a.spec, a.market) << "\n";
    out << "--------------------------------------------------------------------------------------\n";
    out << std::left  << std::setw(24) << "method"
        << std::right << std::setw(12) << "price"
        << std::right << std::setw(12) << "SE"
        << std::right << std::setw(12) << "ms"
        << std::right << std::setw(12) << "var ratio"
        << std::right << std::setw(12) << "efficiency" << "\n";
    out << "--------------------------------------------------------------------------------------\n";
    const TimedResult plain = time_asian(a, engine::AsianMethod::plain, nullptr, a.seed);
    print_asian_row(out, engine::AsianMethod::plain, plain, plain);
    for (auto method : {engine::AsianMethod::antithetic, engine::AsianMethod::geometric_cv,
                        engine::AsianMethod::antithetic_geometric_cv,
                        engine::AsianMethod::delta_cv, engine::AsianMethod::geometric_delta_cv}) {
        print_asian_row(out, method, time_asian(a, method, nullptr, a.seed), plain);
    }
    if (hedge) {
        print_asian_row(out, engine::AsianMethod::neural_cv,
                        time_asian(a, engine::AsianMethod::neural_cv, &*hedge, a.seed), plain);
    }
    if (residual) {
        print_asian_row(out, engine::AsianMethod::combined_cv,
                        time_asian(a, engine::AsianMethod::combined_cv, &*residual, a.seed), plain);
    }
    out << "--------------------------------------------------------------------------------------\n";
    out << "var ratio = (plain SE / SE)^2 at equal paths; efficiency also divides by time\n";
    return 0;
}

int write_asian_study(std::ostream& out, std::ostream& err, int argc, char** argv) {
    const AsianSetup a = parse_asian(argc, argv);
    const auto method = engine::parse_asian_method(get_flag_value(argc, argv, "--method").value_or("plain"));
    if (!method) {
        err << "error: unknown --method\n";
        return 2;
    }
    std::optional<engine::HedgeNetwork> hedge;
    if (auto path = get_flag_value(argc, argv, "--hedge")) {
        try {
            hedge = engine::HedgeNetwork::load(std::string{*path});
        } catch (const std::exception& e) {
            err << "error: " << e.what() << "\n";
            return 3;
        }
        hedge->use_fast_tanh(has_flag(argc, argv, "--fast-tanh"));
    }
    const std::uint64_t reps = get_flag_uint64(argc, argv, "--replications").value_or(1);
    out << "method,seed,price,se,seconds\n" << std::setprecision(17);
    for (std::uint64_t i = 0; i < reps; ++i) {
        const TimedResult r = time_asian(a, *method, hedge ? &*hedge : nullptr, a.seed + i);
        out << engine::asian_method_name(*method) << ',' << a.seed + i << ','
            << r.result.price << ',' << r.result.standard_error << ',' << r.seconds << "\n";
    }
    return 0;
}

}

int engine::cli::run_asian(std::ostream& out, int argc, char** argv) {
    try {
        return print_asian(out, argc, argv);
    } catch (const std::exception& e) {
        out << "error: " << e.what() << "\n";
        return 2;
    }
}

int engine::cli::run_asian_study(std::ostream& out, std::ostream& err, int argc, char** argv) {
    try {
        return write_asian_study(out, err, argc, argv);
    } catch (const std::exception& e) {
        err << "error: " << e.what() << "\n";
        return 2;
    }
}

void engine::cli::print_usage(std::ostream& out) {
    out << "pricing_engine -- options pricing engine demo\n"
        << "\n"
        << "Usage: pricing_engine [SUBCOMMAND] [FLAGS]\n"
        << "\n"
        << "Subcommands:\n"
        << "  price                   Price + Greeks for an option (default)\n"
        << "  convergence             MC convergence sweep at N in {1K, 10K, 100K, 1M, 10M}\n"
        << "  iv --market-price P     Solve for implied volatility from a market price\n"
        << "  asian                   Arithmetic Asian call with every Monte Carlo method\n"
        << "  asian-study             (worker) -- repeated seeds, one CSV row per run\n"
        << "  compare-opt-internal    (worker) -- single timed MC run for `make compare-opt`\n"
        << "  --help | -h | help      Show this banner\n"
        << "\n"
        << "Common flags:\n"
        << "  --S | --spot N          Spot price (default 42)\n"
        << "  --K | --strike N        Strike (default 40)\n"
        << "  --T | --expiry N        Expiry in years (default 0.5)\n"
        << "  --r | --rate N          Risk-free rate (default 0.10)\n"
        << "  --sigma | --vol N       Volatility (default 0.20)\n"
        << "  --paths N               MC paths (default 1000000)\n"
        << "  --seed N                RNG seed (default 42)\n"
        << "  --type call|put | --put Option type (default call)\n"
        << "  --label NAME            (compare-opt-internal) build label, e.g. O0, O2\n"
        << "  --market-price N        (iv) target market price\n"
        << "  --sigma-init N          (iv) Newton initial guess (default 0.20)\n"
        << "  --dates N               (asian) monitoring dates (default 12)\n"
        << "  --pilot N               (asian) pilot paths for CV coefficients (default paths/10)\n"
        << "  --hedge FILE            (asian) hedge network for neural_cv\n"
        << "  --residual-hedge FILE   (asian) hedge network for combined_cv\n"
        << "  --method NAME           (asian-study) plain|antithetic|geometric_cv|delta_cv|\n"
        << "                          geometric_delta_cv|antithetic_geometric_cv|neural_cv|combined_cv\n"
        << "  --fast-tanh             (asian-study) rational tanh in the network instead of std::tanh\n"
        << "  --replications N        (asian-study) independent seeds seed, seed+1, ...\n"
        << "  asian defaults: S=100 K=100 r=0.05 sigma=0.20 T=1 paths=100000\n";
}
