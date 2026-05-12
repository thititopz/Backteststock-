"""
Step 1: Market Data
ดึงข้อมูลราคาหุ้นจาก Yahoo Finance (free, ไม่ต้อง API key)
"""
import yfinance as yf
import pandas as pd


def fetch_ohlcv(symbol: str, start: str, end: str, interval: str = "1d") -> pd.DataFrame:
    """ดึง OHLCV data สำหรับ symbol เดียว"""
    df = yf.download(symbol, start=start, end=end, interval=interval, progress=False, auto_adjust=True)
    # yfinance ใหม่ return MultiIndex columns → flatten
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0].lower() for c in df.columns]
    else:
        df.columns = [c.lower() for c in df.columns]
    df.index.name = "date"
    return df[["open", "high", "low", "close", "volume"]].dropna()


def fetch_multi(symbols: list[str], start: str, end: str, interval: str = "1d") -> dict[str, pd.DataFrame]:
    """ดึง OHLCV หลาย symbol พร้อมกัน"""
    return {sym: fetch_ohlcv(sym, start, end, interval) for sym in symbols}
