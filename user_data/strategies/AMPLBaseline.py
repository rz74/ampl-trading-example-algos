# pragma: no cover
from freqtrade.strategy.interface import IStrategy
from pandas import DataFrame, Series
import numpy as np

from ._base_param_json_mixin import ParamJSONMixin

class AMPLBaseline(IStrategy, ParamJSONMixin):
    # Basic settings
    timeframe = '1h'
    minimal_roi = {"0": 10}  # effectively disabled; we exit via signals
    stoploss = -0.25
    trailing_stop = False

    # Use informative pair if needed (not used here)
    process_only_new_candles = True

    # Load params from params/baseline.json (or env PARAMS_NAME override)
    PARAMS_NAME = "baseline"

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        fast = int(self.param("ema_fast", 12))
        slow = int(self.param("ema_slow", 26))
        atr_len = int(self.param("atr_len", 14))

        df['ema_fast'] = df['close'].ewm(span=fast, adjust=False).mean()
        df['ema_slow'] = df['close'].ewm(span=slow, adjust=False).mean()
        # ATR approximation (True Range rolling mean)
        tr = np.maximum(df['high']-df['low'], np.maximum(abs(df['high']-df['close'].shift(1)), abs(df['low']-df['close'].shift(1))))
        df['atr'] = tr.rolling(atr_len).mean()

        return df

    def populate_buy_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        c = df.copy()
        c.loc[:, 'buy'] = 0
        c.loc[(c['ema_fast'] > c['ema_slow']), 'buy'] = 1
        return c

    def populate_sell_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        c = df.copy()
        c.loc[:, 'sell'] = 0
        # Exit when fast crosses below slow OR ATR stop is hit
        atr_mult = float(self.param("atr_stop_mult", 2.0))
        stop = c['ema_fast'] - atr_mult * c['atr']
        c.loc[(c['ema_fast'] < c['ema_slow']) | (c['close'] < stop), 'sell'] = 1
        return c
