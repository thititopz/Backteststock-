"""
Order-Based Backtest Engine
Steps 3-4: Signal → PnL per trade (คิดเป็น "ไม้")
"""
import pandas as pd


def run(df_with_signals: pd.DataFrame, initial_capital: float = 100_000.0) -> tuple[list[dict], pd.Series]:
    """
    รับ DataFrame ที่มีคอลัมน์ buy/sell แล้ว
    return: trades list และ equity curve
    """
    trades   = []
    equity   = []
    capital  = initial_capital
    position = None  # {"entry_date", "entry_price"}

    for date, row in df_with_signals.iterrows():
        # Open position เมื่อมี buy signal และยังไม่ได้ถือ
        if row.get("buy", False) and position is None:
            shares = capital // row["close"]  # ใช้ capital ทั้งหมดซื้อ
            position = {
                "entry_date":  date,
                "entry_price": row["close"],
                "shares":      shares,
            }

        # Close position เมื่อมี sell signal และถืออยู่
        elif row.get("sell", False) and position is not None:
            pnl = (row["close"] - position["entry_price"]) * position["shares"]
            capital += pnl
            trades.append({
                "entry_date":  position["entry_date"],
                "exit_date":   date,
                "entry_price": round(position["entry_price"], 4),
                "exit_price":  round(row["close"], 4),
                "shares":      position["shares"],
                "pnl":         round(pnl, 2),
                "return_%":    round((row["close"] / position["entry_price"] - 1) * 100, 2),
            })
            position = None

        equity.append(capital)

    equity_series = pd.Series(equity, index=df_with_signals.index, name="equity")
    return trades, equity_series
