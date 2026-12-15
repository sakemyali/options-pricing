#include "catch_amalgamated.hpp"
#include "engine/cli.h"
#include <algorithm>
#include <sstream>
#include <string>
#include <vector>

TEST_CASE("price subcommand emits Hull Set 1 BS call price",
          "[cli][price]") {
    char prog[]   = "pricing_engine";
    char sub[]    = "price";
    char* argv[]  = {prog, sub};
    std::ostringstream oss;
    REQUIRE(engine::cli::run_price(oss, 2, argv) == 0);
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("4.759422"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Delta"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Gamma"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Vega"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Theta"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Rho"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("MC SE"));
}

TEST_CASE("price subcommand --put emits Hull Set 1 BS put price",
          "[cli][price]") {
    char prog[]   = "pricing_engine";
    char sub[]    = "price";
    char put_flag[] = "--put";
    char* argv[]  = {prog, sub, put_flag};
    std::ostringstream oss;
    REQUIRE(engine::cli::run_price(oss, 3, argv) == 0);
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("0.808599"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Put"));
}

TEST_CASE("convergence subcommand emits all five N values",
          "[cli][convergence][.slow]") {
    char prog[] = "pricing_engine";
    char sub[]  = "convergence";
    char* argv[] = {prog, sub};
    std::ostringstream oss;
    REQUIRE(engine::cli::run_convergence(oss, 2, argv) == 0);
    for (const char* n : {"1000", "10000", "100000", "1000000", "10000000"}) {
        REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring(std::string{n}));
    }
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("plain"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("anti"));
}

TEST_CASE("iv subcommand round-trips Hull Set 1 sigma",
          "[cli][iv]") {
    char prog[]    = "pricing_engine";
    char sub[]     = "iv";
    char flag[]    = "--market-price";
    char value[]   = "4.759422392871535";
    char* argv[]   = {prog, sub, flag, value};
    std::ostringstream oss, err;
    REQUIRE(engine::cli::run_iv(oss, err, 4, argv) == 0);
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("Recovered sigma"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("0.20"));
}

TEST_CASE("iv subcommand prints friendly error on missing --market-price",
          "[cli][iv]") {
    char prog[] = "pricing_engine";
    char sub[]  = "iv";
    char* argv[] = {prog, sub};
    std::ostringstream oss, err;
    REQUIRE(engine::cli::run_iv(oss, err, 2, argv) == 2);
    REQUIRE_THAT(err.str(), Catch::Matchers::ContainsSubstring("error"));
}

TEST_CASE("compare-opt-internal emits elapsed + throughput + label",
          "[cli][compare_opt]") {
    char prog[]      = "pricing_engine";
    char sub[]       = "compare-opt-internal";
    char label_flag[]= "--label";
    char label_val[] = "TEST_LBL";
    char paths_flag[]= "--paths";
    char paths_val[] = "10000";
    char* argv[]     = {prog, sub, label_flag, label_val, paths_flag, paths_val};
    std::ostringstream oss;
    REQUIRE(engine::cli::run_compare_opt_internal(oss, 6, argv) == 0);
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("[TEST_LBL]"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("elapsed"));
    REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring("throughput"));
}

TEST_CASE("asian subcommand prices with every method", "[cli][asian]") {
    char prog[] = "pricing_engine";
    char sub[] = "asian";
    char paths_flag[] = "--paths";
    char paths[] = "2000";
    char* argv[] = {prog, sub, paths_flag, paths};
    std::ostringstream oss;
    REQUIRE(engine::cli::run_asian(oss, 4, argv) == 0);
    for (const char* name : {"plain", "antithetic", "geometric_cv", "delta_cv", "geometric_delta_cv",
                             "neural_cv", "combined_cv", "Geometric closed form"}) {
        REQUIRE_THAT(oss.str(), Catch::Matchers::ContainsSubstring(name));
    }
}

TEST_CASE("asian-study writes one CSV row per seed", "[cli][asian]") {
    char prog[] = "pricing_engine";
    char sub[] = "asian-study";
    char method_flag[] = "--method";
    char method[] = "geometric_cv";
    char reps_flag[] = "--replications";
    char reps[] = "3";
    char paths_flag[] = "--paths";
    char paths[] = "500";
    char* argv[] = {prog, sub, method_flag, method, reps_flag, reps, paths_flag, paths};
    std::ostringstream out;
    std::ostringstream err;
    REQUIRE(engine::cli::run_asian_study(out, err, 8, argv) == 0);
    const std::string text = out.str();
    REQUIRE(std::count(text.begin(), text.end(), '\n') == 4);
    REQUIRE_THAT(text, Catch::Matchers::StartsWith("method,seed,price,se,seconds"));
}

TEST_CASE("asian-study rejects an unknown method", "[cli][asian]") {
    char prog[] = "pricing_engine";
    char sub[] = "asian-study";
    char method_flag[] = "--method";
    char method[] = "magic";
    char* argv[] = {prog, sub, method_flag, method};
    std::ostringstream out;
    std::ostringstream err;
    REQUIRE(engine::cli::run_asian_study(out, err, 4, argv) == 2);
}

TEST_CASE("asian-study rejects bad arguments with exit code 2", "[cli][asian][edge]") {
    const std::vector<std::vector<std::string>> cases = {
        {"--method", "plain", "--dates", "-3"},
        {"--method", "plain", "--dates", "0"},
        {"--method", "plain", "--paths", "0"},
        {"--method", "plain", "--strike", "-1"},
        {"--method", "plain", "--expiry", "0"},
        {"--method", "neural_cv"},
    };
    for (const auto& flags : cases) {
        std::vector<std::string> words = {"pricing_engine", "asian-study"};
        words.insert(words.end(), flags.begin(), flags.end());
        std::vector<char*> argv;
        for (auto& w : words) {
            argv.push_back(w.data());
        }
        std::ostringstream out;
        std::ostringstream err;
        REQUIRE(engine::cli::run_asian_study(out, err, static_cast<int>(argv.size()), argv.data()) == 2);
        REQUIRE_THAT(err.str(), Catch::Matchers::StartsWith("error:"));
    }
}
