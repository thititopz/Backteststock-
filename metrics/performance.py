"""
Step 5: Performance Metrics
วัด performance ของ backtest ผ่าน metrics มาตรฐาน
"""
import pandas as pd
import numpy as np


def calc_order_metrics(trades: list[dict]) -> dict:
    """คำนวณ metrics สำหรับ Order-Based backtest"""
    if not trades:
        return {}

    df = pd.DataFrame(trades)
    wins   = df[df["pnl"] > 0]
    losses = df[df["pnl"] <= 0]

    win_rate      = len(wins) / len(df) * 100
    avg_win       = wins["pnl"].mean() if len(wins) else 0
    avg_loss      = losses["pnl"].mean() if len(losses) else 0
    profit_factor = (wins["pnl"].sum() / abs(losses["pnl"].sum())) if len(losses) and losses["pnl"].sum() != 0 else float("inf")

    equity = df["pnl"].cumsum()
    rolling_max = equity.cummax()
    drawdown = equity - rolling_max
    max_drawdown = drawdown.min()

    return {
        "total_trades":   len(df),
        "win_rate_%":     round(win_rate, 2),
        "total_pnl":      round(df["pnl"].sum(), 2),
        "avg_win":        round(avg_win, 2),
        "avg_loss":       round(avg_loss, 2),
        "profit_factor":  round(profit_factor, 3),
        "max_drawdown":   round(max_drawdown, 2),
        "best_trade":     round(df["pnl"].max(), 2),
        "worst_trade":    round(df["pnl"].min(), 2),
    }


def calc_portfolio_metrics(nav_series: pd.Series, risk_free_rate: float = 0.02) -> dict:
    """คำนวณ metrics สำหรับ Portfolio-Based backtest"""
    returns = nav_series.pct_change().dropna()

    total_return   = (nav_series.iloc[-1] / nav_series.iloc[0] - 1) * 100
    annual_return  = ((1 + total_return / 100) ** (252 / len(nav_series)) - 1) * 100
    volatility     = returns.std() * np.sqrt(252) * 100

    sharpe = (annual_return / 100 - risk_free_rate) / (volatility / 100) if volatility != 0 else 0

    rolling_max = nav_series.cummax()
    drawdown = (nav_series - rolling_max) / rolling_max * 100
    max_drawdown = drawdown.min()

    calmar = annual_return / abs(max_drawdown) if max_drawdown != 0 else float("inf")

    return {
        "total_return_%":  round(total_return, 2),
        "annual_return_%": round(annual_return, 2),
        "volatility_%":    round(volatility, 2),
        "sharpe_ratio":    round(sharpe, 3),
        "max_drawdown_%":  round(max_drawdown, 2),
        "calmar_ratio":    round(calmar, 3),
        "start_nav":       round(nav_series.iloc[0], 2),
        "end_nav":         round(nav_series.iloc[-1], 2),
    }
