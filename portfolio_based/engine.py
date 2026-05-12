"""
Portfolio-Based Backtest Engine
Steps 2-4: Multi-asset, Weight Allocation, NAV Calculation
"""
import pandas as pd
import numpy as np


def equal_weight_strategy(prices: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Strategy อย่างง่าย: ถือทุก asset น้ำหนักเท่ากัน (Equal Weight)
    return: DataFrame ของ weights แต่ละวัน
    """
    symbols = list(prices.keys())
    idx     = list(prices.values())[0].index
    weight  = 1.0 / len(symbols)
    weights = pd.DataFrame({sym: weight for sym in symbols}, index=idx)
    return weights


def momentum_rotation_strategy(prices: dict[str, pd.DataFrame], lookback: int = 20) -> pd.DataFrame:
    """
    Strategy: ทุกเดือนเลือก top 50% asset ที่มี momentum สูงสุด
    (momentum = return ย้อนหลัง lookback วัน)
    """
    close = pd.DataFrame({sym: df["close"] for sym, df in prices.items()})
    momentum = close.pct_change(lookback)

    weights_list = []
    for date in close.index:
        row = momentum.loc[date].dropna()
        n_select = max(1, len(row) // 2)
        top = row.nlargest(n_select).index.tolist()
        w = {sym: (1.0 / n_select if sym in top else 0.0) for sym in close.columns}
        weights_list.append(w)

    return pd.DataFrame(weights_list, index=close.index)


def run(
    prices: dict[str, pd.DataFrame],
    initial_nav: float = 1_000_000.0,
    rebalance_freq: str = "ME",  # Month End
    strategy_fn=None,
) -> tuple[pd.Series, pd.DataFrame]:
    """
    รัน portfolio backtest
    return: NAV series, holdings DataFrame
    """
    if strategy_fn is None:
        strategy_fn = equal_weight_strategy

    close = pd.DataFrame({sym: df["close"] for sym, df in prices.items()}).dropna()
    weights = strategy_fn(prices)
    weights = weights.reindex(close.index).ffill()

    # คำนวณ daily returns ของแต่ละ asset
    returns = close.pct_change().fillna(0)

    # NAV update ทุกวัน
    nav_values = [initial_nav]
    current_weights = weights.iloc[0]

    rebalance_dates = set(close.resample(rebalance_freq).last().index)

    for i, (date, row_ret) in enumerate(returns.iloc[1:].iterrows(), start=1):
        # portfolio return = weighted sum of asset returns
        port_return = (current_weights * row_ret).sum()
        new_nav = nav_values[-1] * (1 + port_return)
        nav_values.append(new_nav)

        # Rebalance ถ้าถึง schedule
        if date in rebalance_dates:
            current_weights = weights.loc[date]

    nav_series = pd.Series(nav_values, index=close.index, name="NAV")
    return nav_series, weights
