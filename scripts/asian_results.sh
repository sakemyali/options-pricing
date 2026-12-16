#!/bin/sh
set -eu
cd "$(dirname "$0")/.."

OUT=results/asian
RAW=$OUT/raw
PIN=${PIN:-}
PIN_REF=${PIN_REF:-$PIN}
REPS=${REPS:-400}
GEN_REPS=${GEN_REPS:-100}
SKIP_TRAIN=${SKIP_TRAIN:-0}
RESUME=${RESUME:-0}
REF_PATHS=${REF_PATHS:-250000000}
GEN_REF_PATHS=${GEN_REF_PATHS:-10000000}
ENGINE=./build/pricing_engine
MARKET="--spot 100 --rate 0.05 --dates 12"
BASE="$MARKET --strike 100 --vol 0.20 --expiry 1"
HARD="$MARKET --strike 100 --vol 0.50 --expiry 3"

mkdir -p "$RAW" models
make
echo "file,case,method,network,paths,flags" > "$RAW/manifest.csv"
echo "file,case,method,network,paths,flags" > "$RAW/references.csv"

train() {
    name=$1
    shift
    uv run --project scripts python scripts/train_hedge.py \
        --weights "models/asian_$name.txt" --info "$OUT/train_$name.json" "$@"
}

study() {
    case_name=$1 method=$2 network=$3 paths=$4 reps=$5 run_seed=$6 flags=$7
    file="${case_name}__${method}__${network}__${paths}.csv"
    hedge=""
    net=${network%@fast}
    if [ "$net" != "none" ]; then
        hedge="--hedge models/asian_$net.txt"
    fi
    if [ "$net" != "$network" ]; then
        hedge="$hedge --fast-tanh"
    fi
    if [ "$RESUME" != 1 ] || [ ! -s "$RAW/$file" ]; then
        $PIN $ENGINE asian-study $flags --method "$method" $hedge --paths "$paths" \
            --pilot $((paths / 10)) --replications "$reps" --seed "$run_seed" > "$RAW/$file"
    fi
    echo "$file,$case_name,$method,$network,$paths,$flags" >> "$RAW/manifest.csv"
}

reference() {
    case_name=$1 paths=$2 flags=$3
    file="${case_name}__reference.csv"
    if [ "$RESUME" != 1 ] || [ ! -s "$RAW/$file" ]; then
        $PIN_REF $ENGINE asian-study $flags --method geometric_cv --paths "$paths" \
            --pilot 1000000 --replications 4 --seed 900000000 > "$RAW/$file"
    fi
    echo "$file,$case_name,reference,none,$paths,$flags" >> "$RAW/references.csv"
}

all_methods() {
    case_name=$1 prefix=$2 paths=$3 reps=$4 first_seed=$5 flags=$6
    study "$case_name" plain none "$paths" "$reps" "$first_seed" "$flags"
    study "$case_name" antithetic none "$paths" "$reps" $((first_seed + 10000)) "$flags"
    study "$case_name" geometric_cv none "$paths" "$reps" $((first_seed + 20000)) "$flags"
    study "$case_name" neural_cv "${prefix}_hedge" "$paths" "$reps" $((first_seed + 30000)) "$flags"
    study "$case_name" combined_cv "${prefix}_residual" "$paths" "$reps" $((first_seed + 40000)) "$flags"
    study "$case_name" delta_cv none "$paths" "$reps" $((first_seed + 50000)) "$flags"
    study "$case_name" geometric_delta_cv none "$paths" "$reps" $((first_seed + 60000)) "$flags"
    study "$case_name" antithetic_geometric_cv none "$paths" "$reps" $((first_seed + 70000)) "$flags"
}

if [ "$SKIP_TRAIN" != 1 ]; then
    train base_hedge $BASE --target payoff --reference tests/data/asian_base_hedge_reference.txt
    train base_residual $BASE --target residual
    train base_residual_w8d1 $BASE --target residual --width 8 --depth 1
    train base_residual_w16d2 $BASE --target residual --width 16 --depth 2
    train base_residual_w4d1 $BASE --target residual --width 4 --depth 1
    train hard_hedge $HARD --target payoff
    train hard_residual $HARD --target residual
fi

GEN_CASES="vol_0.10:100:0.10:1 vol_0.15:100:0.15:1 vol_0.30:100:0.30:1 vol_0.40:100:0.40:1
strike_80:80:0.20:1 strike_90:90:0.20:1 strike_110:110:0.20:1 strike_120:120:0.20:1
expiry_0.5:100:0.20:0.5 expiry_2:100:0.20:2"

gen_flags() {
    echo "$1" | awk -F: -v market="$MARKET" '{ print market " --strike " $2 " --vol " $3 " --expiry " $4 }'
}

references() {
    reference base "$REF_PATHS" "$BASE"
    reference hard "$REF_PATHS" "$HARD"
    for item in $GEN_CASES; do
        reference "gen_${item%%:*}" "$GEN_REF_PATHS" "$(gen_flags "$item")"
    done
}

references > "$RAW/references.log" 2>&1 &
REF_PID=$!

all_methods base base 10000 "$REPS" 1000000 "$BASE"
all_methods base base 1000 "$REPS" 2000000 "$BASE"
all_methods hard hard 10000 "$REPS" 3000000 "$HARD"
study base combined_cv base_residual_w8d1 10000 "$REPS" 4000000 "$BASE"
study base combined_cv base_residual_w16d2 10000 "$REPS" 4100000 "$BASE"
study base combined_cv base_residual_w4d1 10000 "$REPS" 4200000 "$BASE"
fast_seed=4300000
for net in base_hedge base_residual base_residual_w16d2 base_residual_w8d1 base_residual_w4d1; do
    method=combined_cv
    [ "$net" = base_hedge ] && method=neural_cv
    study base "$method" "$net@fast" 10000 "$REPS" "$fast_seed" "$BASE"
    fast_seed=$((fast_seed + 10000))
done
study hard neural_cv hard_hedge@fast 10000 "$REPS" "$fast_seed" "$HARD"
study hard combined_cv hard_residual@fast 10000 "$REPS" $((fast_seed + 10000)) "$HARD"

gen_seed=5000000
for item in $GEN_CASES; do
    all_methods "gen_${item%%:*}" base 10000 "$GEN_REPS" "$gen_seed" "$(gen_flags "$item")"
    gen_seed=$((gen_seed + 100000))
done

wait "$REF_PID"
uv run --project scripts python scripts/asian_tables.py "$RAW" "$OUT"
