#!/usr/bin/env python3
"""US analogue of the Broad menu (research only): total-return ETFs SPY, MDY, XLP, plus gold futures, 13-week T-bill. Month-end, dividends reinvested."""
import pandas as pd, yfinance as yf
T = {"SPY": "SPY", "MDY": "MDY", "XLP": "XLP", "VTI": "VTI", "GOLD": "GC=F", "GLD": "GLD", "IRX": "^IRX"}
out = []
for k, t in T.items():
    d = yf.download(t, start="1993-01-01", interval="1mo", progress=False, auto_adjust=True)
    if d.empty: print("EMPTY", t); continue
    c = d["Close"]; c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    out.append(c.rename(k)); print(k, c.index.min().date(), c.index.max().date(), len(c))
df = pd.concat(out, axis=1).sort_index(); df.index.name = "month"
df.to_csv("research/us_monthly.csv", float_format="%.6g")
