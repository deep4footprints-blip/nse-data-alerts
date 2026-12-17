#!/usr/bin/env python3
"""Long monthly histories for multi-asset research (not used by the app).
Writes research/macro_daily.csv: date plus closes of ^NDX, ^GSPC, INR=X, SI=F, GC=F (Yahoo) and India 10-year yield (FRED, monthly, forward-filled)."""
import io
import sys
import pandas as pd
import requests
import yfinance as yf

T = {"NIFTY": "^NSEI", "INDIAVIX": "^INDIAVIX", "NDX": "^NDX", "SPX": "^GSPC", "USDINR": "INR=X", "SILVER": "SI=F", "GOLDUSD": "GC=F"}
frames = []
for k, t in T.items():
    d = yf.download(t, start="2003-01-01", progress=False, auto_adjust=False)
    if d.empty:
        print("EMPTY", t); continue
    c = d["Close"]
    c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    frames.append(c.rename(k))
    print(k, c.index.min().date(), c.index.max().date(), len(c))
df = pd.concat(frames, axis=1)
fred = {}
for k, sid in {"IN10Y": "INDIRLTLT01STM", "US10Y": "GS10"}.items():
    try:
        r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        s = pd.read_csv(io.StringIO(r.text))
        s.columns = ["date", k]; s["date"] = pd.to_datetime(s["date"]); s[k] = pd.to_numeric(s[k], errors="coerce")
        fred[k] = s.set_index("date")[k]
        print(k, s["date"].min().date(), s["date"].max().date(), len(s))
    except Exception as e:
        print("FRED fail", k, e)
out = df.copy()
for k, s in fred.items():
    out = out.join(s.rename(k), how="outer")
out = out.sort_index().ffill()
out.index.name = "date"
out.to_csv("research/macro_daily.csv", float_format="%.6g")
print("rows", len(out))
