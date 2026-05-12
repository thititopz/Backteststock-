"""
Step 2: Strategy — Momentum (EMA Crossover)
เมื่อ EMA fast ตัด EMA slow ขึ้น → Buy Signal
เมื่อ EMA fast ตัด EMA slow ลง → Sell Signal
"""
import pandas as pd


def generate_signals(df: pd.DataFrame, fast: int = 10, slow: int = 30) -> pd.DataFrame:
    out = df.copy()
    out["ema_fast"] = out["close"].ewm(span=fast).mean()
    out["ema_slow"] = out["close"].ewm(span=slow).mean()

    out["signal"] = 0
    out.loc[out["ema_fast"] > out["ema_slow"], "signal"] = 1   # bullish
    out.loc[out["ema_fast"] < out["ema_slow"], "signal"] = -1  # bearish

    # เปลี่ยนแปลง signal = จุด entry/exit
    out["signal_change"] = out["signal"].diff()
    out["buy"]  = out["signal_change"] > 0   # fast cross slow ขึ้น
    out["sell"] = out["signal_change"] < 0   # fast cross slow ลง
    return out
