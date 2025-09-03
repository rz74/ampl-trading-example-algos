# pragma: no cover
from freqtrade.strategy.interface import IStrategy
from pandas import DataFrame
import numpy as np

from ._base_param_json_mixin import ParamJSONMixin

class MeanReversionAMPL(IStrategy, ParamJSONMixin):
    timeframe = '1h'
    minimal_roi = {"0": 10}
    stoploss = -0.20
    trailing_stop = False
    process_only_new_candles = True

    PARAMS_NAME = "meanrev_default"

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        rsi_len = int(self.param("rsi_len", 14))
        # RSI implementation
        delta = df['close'].diff()
        up = np.where(delta > 0, delta, 0.0)
        down = np.where(delta < 0, -delta, 0.0)
        roll_up = DataFrame(up).rolling(rsi_len).mean()
        roll_down = DataFrame(down).rolling(rsi_len).mean()
        rs = roll_up / (roll_down + 1e-9)
        df['rsi'] = 100 - (100 / (1 + rs))
        df['bb_mid'] = df['close'].rolling(20).mean()
        df['bb_std'] = df['close'].rolling(20).std()
        df['bb_low'] = df['bb_mid'] - 2*df['bb_std']
        df['bb_high'] = df['bb_mid'] + 2*df['bb_std']
        return df

    def populate_buy_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        c = df.copy()
        c.loc[:, 'buy'] = 0
        rsi_buy = float(self.param("rsi_buy", 30))
        c.loc[(c['rsi'] < rsi_buy) & (c['close'] < c['bb_low']), 'buy'] = 1
        return c

    def populate_sell_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        c = df.copy()
        c.loc[:, 'sell'] = 0
        rsi_sell = float(self.param("rsi_sell", 55))
        c.loc[(c['rsi'] > rsi_sell) | (c['close'] > c['bb_mid']), 'sell'] = 1
        return c
