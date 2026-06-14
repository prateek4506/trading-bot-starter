# Trading Bot Starter

Paper-trading-first crypto bot scaffold built on Freqtrade.

This project supports long and short signals, but it is intentionally configured for simulation first:

- `dry_run` is `true`
- leverage is hard-coded to `1x`
- no exchange API keys are required
- API server is bound through Docker to `127.0.0.1:8080`
- the default strategy is a conservative baseline, not a profit guarantee

## Why Freqtrade

Freqtrade is a mature open-source crypto trading bot with backtesting, dry-run trading, custom Python strategies, and futures support. Freqtrade futures/shorting requires:

- config: `"trading_mode": "futures"`
- config: `"margin_mode": "isolated"` or another supported mode
- futures pair names like `BTC/USDT:USDT`
- strategy: `can_short = True`

Docs:

- https://www.freqtrade.io/en/stable/
- https://www.freqtrade.io/en/stable/leverage/
- https://www.freqtrade.io/en/stable/strategy-customization/

## Project Layout

```text
.
├── docker-compose.yml
├── Makefile
├── user_data
│   ├── config.paper.json
│   └── strategies
│       └── SafeTrendLongShort.py
└── scripts
    ├── backtest.sh
    └── download-data.sh
```

## Quick Start

```bash
cd ~/Documents/trading-bot-starter
make init
make install
make check
make download
make backtest
make start
```

The local Freqtrade API/UI endpoint is:

```text
http://127.0.0.1:8080
```

Default local credentials are in `user_data/config.paper.json`.

Runtime commands:

```bash
make status
make logs
make stop
```

## Strategy

`SafeTrendLongShort` is a simple trend-following baseline:

- Long entry: fast EMA above slow EMA, price above 200 EMA, RSI confirms upward momentum.
- Short entry: fast EMA below slow EMA, price below 200 EMA, RSI confirms downward momentum.
- Exits: trend flip, RSI exhaustion, ROI, stop-loss, and trailing stop.
- Leverage: fixed at `1x`.

This is intentionally boring. Boring is a feature at the start.

## Safety Rules

Do not switch to live trading until all of these are true:

1. At least several months of backtests across different market regimes look acceptable.
2. Paper trading has run for multiple weeks without operational issues.
3. Max drawdown is small enough that you can emotionally and financially tolerate it.
4. You understand exchange fees, funding rates, liquidation, slippage, and API outages.
5. API keys are withdrawal-disabled, IP-restricted, and scoped only to trading.

## Moving Toward Live Trading Later

Live trading should be a deliberate separate change:

1. Keep a copy of `config.paper.json`.
2. Create a new `config.live.json`.
3. Set `dry_run` to `false`.
4. Add restricted exchange API keys.
5. Keep leverage at `1x` first.
6. Start with tiny position sizing.

Do not trade money you cannot afford to lose.
