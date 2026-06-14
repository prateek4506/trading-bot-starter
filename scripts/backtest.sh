#!/usr/bin/env bash
set -euo pipefail

docker compose run --rm freqtrade backtesting \
  --config /freqtrade/user_data/config.paper.json \
  --strategy SafeTrendLongShort \
  --timerange "${1:-20240101-}"
