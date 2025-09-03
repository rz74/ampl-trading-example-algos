#!/usr/bin/env bash
set -euo pipefail

# Run parameter sweeps across multiple strategies with Dockerized Freqtrade.
# Usage:
#   bash user_data/sweep.sh
# or
#   STRATEGIES="AMPLBaseline MeanReversionAMPL MomentumAMPL" PARAMSETS="baseline meanrev_default momentum_fast" bash user_data/sweep.sh
#
# Results:
# - Raw backtest outputs in user_data/backtest_results/
# - Aggregated manifest at user_data/results/manifest.json (for web viewer)

: "${STRATEGIES:=AMPLBaseline MeanReversionAMPL MomentumAMPL}"
: "${PARAMSETS:=baseline meanrev_default momentum_fast}"
: "${TIMEFRAME:=1h}"
: "${CONFIG:=user_data/config.json}"

echo "[sweep] Strategies: ${STRATEGIES}"
echo "[sweep] Paramsets : ${PARAMSETS}"
echo "[sweep] Timeframe : ${TIMEFRAME}"
echo "[sweep] Config    : ${CONFIG}"

for strat in ${STRATEGIES}; do
  for pset in ${PARAMSETS}; do
    echo "==> Backtesting ${strat} with PARAMS_NAME=${pset}"
    PARAMS_NAME="${pset}" docker compose run --rm       -e PARAMS_NAME="${pset}"       -e FT_USERDATA_DIR="user_data"       freqtrade backtesting         --config "${CONFIG}"         --strategy "${strat}"         -i "${TIMEFRAME}"
  done
done

echo "==> Collecting results into user_data/results/manifest.json"
docker compose run --rm -e FT_USERDATA_DIR="user_data"   -v "$(pwd)/user_data:/app/user_data"   freqtrade /usr/local/bin/python user_data/scripts/collect_results.py
echo "==> Done."
