"""
Portfolio-Based Backtest Runner
ตัวอย่าง: Multi-asset portfolio ปี 2022-2024
"""
import sys
sys.path.insert(0, ".")

from data.market_data import fetch_multi
from portfolio_based.engine import run, equal_weight_strategy, momentum_rotation_strategy
from metrics.performance import calc_portfolio_metrics


def print_metrics(label: str, metrics: dict):
    print(f"\n{'='*50}")
    print(f"  {label}")
    print(f"{'='*50}")
    for k, v in metrics.items():
        print(f"  {k:<22} {v}")


def backtest_portfolio(symbols: list[str], start: str, end: str, strategy_name: str = "equal_weight"):
    print(f"\n[Portfolio-Based Backtest] {symbols}")
    print(f"  Period: {start} → {end} | Strategy: {strategy_name}")

    # Step 1: Multi-Asset Market Data
    prices = fetch_multi(symbols, start=start, end=end)
    for sym, df in prices.items():
        print(f"  {sym}: {len(df)} วัน")

    # Step 2: เลือก Strategy
    strat_fn = equal_weight_strategy if strategy_name == "equal_weight" else momentum_rotation_strategy

    # Step 3-4: Weight Allocation + NAV Update
    nav, weights = run(prices, initial_nav=1_000_000, rebalance_freq="ME", strategy_fn=strat_fn)

    print(f"\n  NAV เริ่มต้น:  {nav.iloc[0]:>15,.2f} บาท")
    print(f"  NAV สิ้นสุด:  {nav.iloc[-1]:>15,.2f} บาท")
    print(f"  NAV สูงสุด:   {nav.max():>15,.2f} บาท")
    print(f"  NAV ต่ำสุด:   {nav.min():>15,.2f} บาท")

    # Step 5: Performance Metrics
    metrics = calc_portfolio_metrics(nav, risk_free_rate=0.02)
    print_metrics(f"Portfolio ({strategy_name})", metrics)

    # แสดง weights ล่าสุด
    latest_w = weights.iloc[-1]
    print(f"\n  Weight ล่าสุด:")
    for sym, w in latest_w.items():
        print(f"    {sym:<12} {w*100:.1f}%")

    return nav, metrics


if __name__ == "__main__":
    start, end = "2022-01-01", "2024-12-31"

    # Portfolio 1: หุ้นเทคโนโลยี — Equal Weight
    tech_symbols = ["AAPL", "MSFT", "NVDA", "GOOGL", "META"]
    backtest_portfolio(tech_symbols, start, end, "equal_weight")

    # Portfolio 2: Diversified — Equal Weight
    diversified = ["AAPL", "BTC-USD", "GLD", "TLT", "SPY"]
    backtest_portfolio(diversified, start, end, "equal_weight")

    # Portfolio 3: Momentum Rotation (เลือก top 50% ทุกเดือน)
    universe = ["AAPL", "MSFT", "NVDA", "GOOGL", "META", "AMZN", "TSLA"]
    backtest_portfolio(universe, start, end, "momentum_rotation")

    print("\n\nPortfolio-Based Backtest เสร็จสิ้น!")
