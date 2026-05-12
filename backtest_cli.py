"""
CLI script สำหรับ /backteststock command
Usage: python backtest_cli.py SYMBOL [START] [END] [strategy]
"""
import sys
sys.path.insert(0, ".")

from data.market_data import fetch_ohlcv
from strategies.momentum import generate_signals as mom_sig
from strategies.mean_reversion import generate_signals as mr_sig
from order_based.engine import run
from metrics.performance import calc_order_metrics

args     = sys.argv[1:]
symbol   = args[0] if len(args) > 0 else "AAPL"
start    = args[1] if len(args) > 1 else "2022-01-01"
end      = args[2] if len(args) > 2 else "2024-12-31"
strategy = args[3] if len(args) > 3 else "both"

strategies = ["momentum", "mean_reversion"] if strategy == "both" else [strategy]

print(f"\nBacktest: {symbol} | {start} -> {end}")
df = fetch_ohlcv(symbol, start=start, end=end)
print(f"ดึงข้อมูลสำเร็จ: {len(df)} วัน\n")

for strat in strategies:
    sig_fn = mom_sig if strat == "momentum" else mr_sig
    df_sig = sig_fn(df)
    trades, equity = run(df_sig, initial_capital=100_000)
    metrics = calc_order_metrics(trades)

    print(f"{'='*50}")
    print(f"  {symbol} — {strat.upper()}")
    print(f"{'='*50}")
    for k, v in metrics.items():
        print(f"  {k:<22} {v}")

    if trades:
        print(f"\n  Trades ทั้งหมด {len(trades)} ไม้:")
        print(f"  {'Entry':10} {'Exit':10} {'Entry$':>8} {'Exit$':>8} {'PnL':>10} {'Return%':>8}")
        print(f"  {'-'*60}")
        for t in trades:
            print(f"  {str(t['entry_date'])[:10]:10} {str(t['exit_date'])[:10]:10} "
                  f"{t['entry_price']:>8.2f} {t['exit_price']:>8.2f} "
                  f"{t['pnl']:>10.2f} {t['return_%']:>7.2f}%")
    print()
