#!/usr/bin/env python3
"""Fetch daily closing prices for the workbench's real-data universe.

Writes one JSON file per symbol to data/prices/ and a manifest to data/index.json.
Each series keeps the most recent WINDOW trading days, using dividend- and split-
adjusted closes. Run once a day by .github/workflows/fetch-prices.yml.
"""
import json
import pathlib
import sys
from datetime import datetime, timezone

import yfinance as yf

WINDOW = 750  # matches the workbench's N (trading days per series)

UNIVERSE = [
    # Taiwan
    ("2330.TW", "台積電 TSMC", "TW", "TWD"),
    ("0050.TW", "元大台灣50 Yuanta Taiwan 50 ETF", "TW", "TWD"),
    ("0056.TW", "元大高股息 Yuanta High Dividend ETF", "TW", "TWD"),
    ("2317.TW", "鴻海 Hon Hai", "TW", "TWD"),
    ("2454.TW", "聯發科 MediaTek", "TW", "TWD"),
    ("2308.TW", "台達電 Delta Electronics", "TW", "TWD"),
    ("2881.TW", "富邦金 Fubon Financial", "TW", "TWD"),
    ("2882.TW", "國泰金 Cathay Financial", "TW", "TWD"),
    ("2412.TW", "中華電 Chunghwa Telecom", "TW", "TWD"),
    # Hong Kong
    ("0700.HK", "騰訊控股 Tencent", "HK", "HKD"),
    ("0005.HK", "匯豐控股 HSBC Holdings", "HK", "HKD"),
    ("9988.HK", "阿里巴巴-SW Alibaba", "HK", "HKD"),
    ("1299.HK", "友邦保險 AIA Group", "HK", "HKD"),
    ("0939.HK", "建設銀行 China Construction Bank", "HK", "HKD"),
    ("2800.HK", "盈富基金 Tracker Fund of Hong Kong", "HK", "HKD"),
    # Mainland China (A-shares)
    ("600519.SS", "貴州茅台 Kweichow Moutai", "CN", "CNY"),
    ("000858.SZ", "五糧液 Wuliangye", "CN", "CNY"),
    ("601318.SS", "中國平安 Ping An", "CN", "CNY"),
    ("600036.SS", "招商銀行 China Merchants Bank", "CN", "CNY"),
    ("000333.SZ", "美的集團 Midea Group", "CN", "CNY"),
    # United States
    ("AAPL", "Apple", "US", "USD"),
    ("MSFT", "Microsoft", "US", "USD"),
    ("NVDA", "NVIDIA", "US", "USD"),
    ("GOOGL", "Alphabet", "US", "USD"),
    ("AMZN", "Amazon", "US", "USD"),
    ("META", "Meta Platforms", "US", "USD"),
    ("TSLA", "Tesla", "US", "USD"),
    ("BRK-B", "Berkshire Hathaway", "US", "USD"),
    ("JPM", "JPMorgan Chase", "US", "USD"),
    ("V", "Visa", "US", "USD"),
    ("UNH", "UnitedHealth", "US", "USD"),
    ("XOM", "Exxon Mobil", "US", "USD"),
    ("SPY", "SPDR S&P 500 ETF", "US", "USD"),
    ("QQQ", "Invesco QQQ (Nasdaq-100) ETF", "US", "USD"),
    ("DIA", "SPDR Dow Jones Industrial Average ETF", "US", "USD"),
    ("IWM", "iShares Russell 2000 ETF", "US", "USD"),
    ("EFA", "iShares MSCI EAFE ETF", "US", "USD"),
    ("EEM", "iShares MSCI Emerging Markets ETF", "US", "USD"),
    ("VT", "Vanguard Total World Stock ETF", "US", "USD"),
    ("GLD", "SPDR Gold Shares", "US", "USD"),
    ("TLT", "iShares 20+ Year Treasury Bond ETF", "US", "USD"),
    # Japan
    ("7203.T", "Toyota Motor", "JP", "JPY"),
    ("6758.T", "Sony Group", "JP", "JPY"),
    ("9984.T", "SoftBank Group", "JP", "JPY"),
    ("8306.T", "Mitsubishi UFJ Financial", "JP", "JPY"),
    ("6861.T", "Keyence", "JP", "JPY"),
    ("1321.T", "Nomura Nikkei 225 ETF", "JP", "JPY"),
    # Korea
    ("005930.KS", "Samsung Electronics", "KR", "KRW"),
    ("000660.KS", "SK hynix", "KR", "KRW"),
    ("005380.KS", "Hyundai Motor", "KR", "KRW"),
    # Europe
    ("ASML.AS", "ASML Holding", "EU", "EUR"),
    ("SAP.DE", "SAP", "EU", "EUR"),
    ("SIE.DE", "Siemens", "EU", "EUR"),
    ("MC.PA", "LVMH", "EU", "EUR"),
    ("TTE.PA", "TotalEnergies", "EU", "EUR"),
    ("NESN.SW", "Nestle", "EU", "CHF"),
    ("NOVN.SW", "Novartis", "EU", "CHF"),
    # United Kingdom (prices in pence)
    ("SHEL.L", "Shell", "UK", "GBX"),
    ("AZN.L", "AstraZeneca", "UK", "GBX"),
    ("HSBA.L", "HSBC Holdings (London)", "UK", "GBX"),
    ("ULVR.L", "Unilever", "UK", "GBX"),
    # India
    ("RELIANCE.NS", "Reliance Industries", "IN", "INR"),
    ("TCS.NS", "Tata Consultancy Services", "IN", "INR"),
    ("HDFCBANK.NS", "HDFC Bank", "IN", "INR"),
    ("INFY.NS", "Infosys", "IN", "INR"),
    # Australia
    ("BHP.AX", "BHP Group", "AU", "AUD"),
    ("CBA.AX", "Commonwealth Bank of Australia", "AU", "AUD"),
    # Canada
    ("RY.TO", "Royal Bank of Canada", "CA", "CAD"),
    ("SHOP.TO", "Shopify", "CA", "CAD"),
    # Singapore
    ("D05.SI", "DBS Group", "SG", "SGD"),
    # Indices
    ("^TWII", "台灣加權指數 TAIEX", "IDX", "TWD"),
    ("^GSPC", "S&P 500 Index", "IDX", "USD"),
    ("^IXIC", "Nasdaq Composite", "IDX", "USD"),
    ("^N225", "Nikkei 225", "IDX", "JPY"),
    ("^HSI", "恒生指數 Hang Seng Index", "IDX", "HKD"),
    ("^KS11", "KOSPI", "IDX", "KRW"),
    # Futures (continuous front month)
    ("ES=F", "E-mini S&P 500", "FUT", "USD"),
    ("NQ=F", "E-mini Nasdaq-100", "FUT", "USD"),
    ("YM=F", "E-mini Dow", "FUT", "USD"),
    ("RTY=F", "E-mini Russell 2000", "FUT", "USD"),
    ("CL=F", "Crude Oil (WTI)", "FUT", "USD"),
    ("GC=F", "Gold", "FUT", "USD"),
]

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "prices"
SOURCE = "Yahoo Finance via yfinance (daily OHLCV, dividend- and split-adjusted)"


def fetch(symbol):
    df = yf.download(symbol, period="5y", interval="1d", auto_adjust=True,
                     progress=False, threads=False)
    if df is None or df.empty:
        raise RuntimeError("no data returned")

    def col(name):
        c = df[name]
        if hasattr(c, "columns"):  # yfinance may return a one-column frame
            c = c.iloc[:, 0]
        return c

    frame = {k: col(k) for k in ("Open", "High", "Low", "Close", "Volume")}
    close = frame["Close"].dropna().tail(WINDOW)
    if len(close) < WINDOW:
        raise RuntimeError(f"only {len(close)} trading days, need {WINDOW}")
    idx = close.index
    dates = [d.strftime("%Y-%m-%d") for d in idx]

    def series(name, digits=4):
        v = frame[name].reindex(idx).ffill().fillna(0)
        return [round(float(x), digits) for x in v.values]

    return dates, series("Close"), {
        "open": series("Open"), "high": series("High"), "low": series("Low"),
        "volume": [int(x) for x in frame["Volume"].reindex(idx).fillna(0).values],
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    failures = []
    for symbol, name, market, currency in UNIVERSE:
        try:
            dates, values, ohlv = fetch(symbol)
        except Exception as exc:  # keep going; report at the end
            failures.append({"symbol": symbol, "error": str(exc)})
            print(f"FAILED {symbol}: {exc}", file=sys.stderr)
            continue
        file_name = symbol.replace(".", "_").replace("-", "_").replace("=", "_").replace("^", "_") + ".json"
        payload = {
            "symbol": symbol, "name": name, "market": market, "currency": currency,
            "source": SOURCE, "dates": dates, "close": values,
            "open": ohlv["open"], "high": ohlv["high"], "low": ohlv["low"], "volume": ohlv["volume"],
        }
        (OUT / file_name).write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        manifest.append({"symbol": symbol, "name": name, "market": market, "currency": currency,
                         "n": len(values), "start": dates[0], "end": dates[-1],
                         "file": f"data/prices/{file_name}"})
        print(f"ok {symbol}: {len(values)} days, {dates[0]} to {dates[-1]}")

    if not manifest:
        print("no symbols fetched; keeping previous data", file=sys.stderr)
        return 1
    index = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "source": SOURCE,
        "window_days": WINDOW,
        "symbols": manifest,
        "failures": failures,
    }
    (ROOT / "data" / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
