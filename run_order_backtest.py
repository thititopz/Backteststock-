"""
Order-Based Backtest Runner
ตัวอย่าง: EMA Crossover บน AAPL ปี 2022-2024
"""
import sys
sys.path.insert(0, ".")

from data.market_data import fetch_ohlcv
from strategies.momentum import generate_signals
from strategies.mean_reversion import generate_signals as mr_signals
from order_based.engine import run
from metrics.performance import calc_order_metrics


def print_metrics(label: str, metrics: dict):
    print(f"\n{'='*50}")
    print(f"  {label}")
    print(f"{'='*50}")
    for k, v in metrics.items():
        print(f"  {k:<22} {v}")


def backtest_order(symbol: str, start: str, end: str, strategy: str = "momentum"):
    print(f"\n[Order-Based Backtest] {symbol} | {start} → {end} | Strategy: {strategy}")

    # Step 1: Market Data
    df = fetch_ohlcv(symbol, start=start, end=end)
    print(f"  ดึงข้อมูลสำเร็จ: {len(df)} วัน")

    # Step 2-3: Strategy + Signal Generation
    if strategy == "momentum":
        df_sig = generate_signals(df, fast=10, slow=30)
    else:
        df_sig = mr_signals(df, window=20, num_std=2.0)

    buy_count  = df_sig["buy"].sum()
    sell_count = df_sig["sell"].sum()
    print(f"  Buy signals: {buy_count} | Sell signals: {sell_count}")

    # Step 4: PnL Calculation
    trades, equity = run(df_sig, initial_capital=100_000)
    print(f"  Trades ทั้งหมด: {len(trades)} ไม้")

    # Step 5: Performance Metrics
    metrics = calc_order_metrics(trades)
    print_metrics(f"{symbol} — {strategy.upper()}", metrics)

    # แสดง 5 trades แรก
    if trades:
        print(f"\n  Trades ตัวอย่าง (5 ไม้แรก):")
        print(f"  {'Entry':10} {'Exit':10} {'Entry$':>8} {'Exit$':>8} {'PnL':>10} {'Return%':>8}")
        print(f"  {'-'*60}")
        for t in trades[:5]:
            print(f"  {str(t['entry_date'])[:10]:10} {str(t['exit_date'])[:10]:10} "
                  f"{t['entry_price']:>8.2f} {t['exit_price']:>8.2f} "
                  f"{t['pnl']:>10.2f} {t['return_%']:>7.2f}%")

    return metrics


if __name__ == "__main__":
    # ทดสอบ 3 หุ้น ด้วย 2 strategies
    configs = [
        ("AAPL", "2022-01-01", "2024-12-31", "momentum"),
        ("AAPL", "2022-01-01", "2024-12-31", "mean_reversion"),
        ("NVDA", "2022-01-01", "2024-12-31", "momentum"),
        ("BTC-USD", "2022-01-01", "2024-12-31", "momentum"),
    ]

    for symbol, start, end, strat in configs:
        backtest_order(symbol, start, end, strat)

    print("\n\nOrder-Based Backtest เสร็จสิ้น!")
