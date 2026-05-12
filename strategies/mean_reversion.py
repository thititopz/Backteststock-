"""
Step 2: Strategy — Mean Reversion (Bollinger Bands)
ราคาแตะ Lower Band → Oversold → Buy Signal
ราคาแตะ Upper Band → Overbought → Sell Signal
"""
import pandas as pd


def generate_signals(df: pd.DataFrame, window: int = 20, num_std: float = 2.0) -> pd.DataFrame:
    out = df.copy()
    out["ma"]     = out["close"].rolling(window).mean()
    out["std"]    = out["close"].rolling(window).std()
    out["upper"]  = out["ma"] + num_std * out["std"]
    out["lower"]  = out["ma"] - num_std * out["std"]

    out["signal"] = 0
    out.loc[out["close"] <= out["lower"], "signal"] = 1   # oversold → buy
    out.loc[out["close"] >= out["upper"], "signal"] = -1  # overbought → sell

    out["signal_change"] = out["signal"].diff().fillna(0)
    out["buy"]  = (out["signal"] == 1) & (out["signal"].shift(1) != 1)
    out["sell"] = (out["signal"] == -1) & (out["signal"].shift(1) != -1)
    return out
