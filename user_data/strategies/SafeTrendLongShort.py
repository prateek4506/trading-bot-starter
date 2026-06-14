from functools import reduce

from freqtrade.strategy import IStrategy
from pandas import DataFrame


class SafeTrendLongShort(IStrategy):
    """
    Conservative starter strategy for paper trading only.

    It trades with trend confirmation:
    - Long when fast EMA is above slow EMA and RSI confirms upward momentum.
    - Short when fast EMA is below slow EMA and RSI confirms downward momentum.

    This is not a profitable-strategy claim. Treat it as a clean baseline for
    backtesting, paper trading, and risk-control iteration.
    """

    INTERFACE_VERSION = 3

    can_short = True
    timeframe = "5m"
    startup_candle_count = 220
    process_only_new_candles = True

    minimal_roi = {
        "0": 0.025,
        "60": 0.015,
        "180": 0.005
    }

    stoploss = -0.025

    trailing_stop = True
    trailing_stop_positive = 0.01
    trailing_stop_positive_offset = 0.02
    trailing_only_offset_is_reached = True

    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False

    def leverage(
        self,
        pair: str,
        current_time,
        current_rate: float,
        proposed_leverage: float,
        max_leverage: float,
        entry_tag: str | None,
        side: str,
        **kwargs,
    ) -> float:
        # Keep leverage at 1x until the strategy survives a long paper-trading window.
        return 1.0

    @staticmethod
    def _rsi(dataframe: DataFrame, period: int = 14):
        delta = dataframe["close"].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
        relative_strength = avg_gain / avg_loss
        return 100 - (100 / (1 + relative_strength))

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = dataframe["close"].ewm(span=21, adjust=False).mean()
        dataframe["ema_slow"] = dataframe["close"].ewm(span=55, adjust=False).mean()
        dataframe["ema_trend"] = dataframe["close"].ewm(span=200, adjust=False).mean()
        dataframe["rsi"] = self._rsi(dataframe, 14)
        dataframe["volume_mean"] = dataframe["volume"].rolling(30).mean()

        dataframe["trend_up"] = (
            (dataframe["ema_fast"] > dataframe["ema_slow"])
            & (dataframe["close"] > dataframe["ema_trend"])
        )
        dataframe["trend_down"] = (
            (dataframe["ema_fast"] < dataframe["ema_slow"])
            & (dataframe["close"] < dataframe["ema_trend"])
        )

        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        long_conditions = [
            dataframe["volume"] > 0,
            dataframe["volume"] > dataframe["volume_mean"],
            dataframe["trend_up"],
            dataframe["close"] > dataframe["ema_fast"],
            dataframe["rsi"] > 52,
            dataframe["rsi"] < 70,
        ]

        short_conditions = [
            dataframe["volume"] > 0,
            dataframe["volume"] > dataframe["volume_mean"],
            dataframe["trend_down"],
            dataframe["close"] < dataframe["ema_fast"],
            dataframe["rsi"] < 48,
            dataframe["rsi"] > 30,
        ]

        if long_conditions:
            dataframe.loc[reduce(lambda x, y: x & y, long_conditions), ["enter_long", "enter_tag"]] = (
                1,
                "ema_trend_rsi_long",
            )

        if short_conditions:
            dataframe.loc[reduce(lambda x, y: x & y, short_conditions), ["enter_short", "enter_tag"]] = (
                1,
                "ema_trend_rsi_short",
            )

        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        long_exit = [
            dataframe["volume"] > 0,
            (dataframe["ema_fast"] < dataframe["ema_slow"]) | (dataframe["rsi"] > 78),
        ]

        short_exit = [
            dataframe["volume"] > 0,
            (dataframe["ema_fast"] > dataframe["ema_slow"]) | (dataframe["rsi"] < 22),
        ]

        dataframe.loc[reduce(lambda x, y: x & y, long_exit), ["exit_long", "exit_tag"]] = (
            1,
            "trend_or_rsi_exit_long",
        )
        dataframe.loc[reduce(lambda x, y: x & y, short_exit), ["exit_short", "exit_tag"]] = (
            1,
            "trend_or_rsi_exit_short",
        )

        return dataframe
