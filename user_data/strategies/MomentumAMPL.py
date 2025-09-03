# pragma: no cover
from freqtrade.strategy.interface import IStrategy
from pandas import DataFrame

from ._base_param_json_mixin import ParamJSONMixin

class MomentumAMPL(IStrategy, ParamJSONMixin):
    timeframe = '1h'
    minimal_roi = {"0": 10}
    stoploss = -0.22
    trailing_stop = False
    process_only_new_candles = True

    PARAMS_NAME = "momentum_fast"

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        ema = int(self.param("ema_len", 20))
        macd_fast = int(self.param("macd_fast", 12))
        macd_slow = int(self.param("macd_slow", 26))
        macd_sig = int(self.param("macd_signal", 9))

        df['ema'] = df['close'].ewm(span=ema, adjust=False).mean()
        fast = df['close'].ewm(span=macd_fast, adjust=False).mean()
        slow = df['close'].ewm(span=macd_slow, adjust=False).mean()
        df['macd'] = fast - slow
        df['macd_signal'] = df['macd'].ewm(span=macd_sig, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        return df

    def populate_buy_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        c = df.copy()
        c.loc[:, 'buy'] = 0
        c.loc[(c['macd_hist'] > 0) & (c['close'] > c['ema']), 'buy'] = 1
        return c

    def populate_sell_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        c = df.copy()
        c.loc[:, 'sell'] = 0
        c.loc[(c['macd_hist'] < 0) | (c['close'] < c['ema']), 'sell'] = 1
        return c
