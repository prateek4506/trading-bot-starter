#!/usr/bin/env bash
set -euo pipefail

docker compose run --rm freqtrade download-data \
  --config /freqtrade/user_data/config.paper.json \
  --exchange bybit \
  --trading-mode futures \
  --timeframes 5m \
  --pairs BTC/USDT:USDT ETH/USDT:USDT SOL/USDT:USDT \
  --timerange 20240101-
