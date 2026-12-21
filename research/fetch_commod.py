#!/usr/bin/env python3
"""Month-end adjusted closes of US-listed commodity futures ETFs (roll costs included), US 13-week T-bill yield, USD/INR and silver (research only)."""
import pandas as pd, yfinance as yf
T = {"USO": "USO", "DBB": "DBB", "UNG": "UNG", "DBC": "DBC", "CPER": "CPER", "IRX": "^IRX", "USDINR": "INR=X", "SILVERUSD": "SI=F"}
out = []
for k, t in T.items():
    d = yf.download(t, start="2005-01-01", interval="1mo", progress=False, auto_adjust=True)
    if d.empty: print("EMPTY", t); continue
    c = d["Close"]; c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    out.append(c.rename(k)); print(k, c.index.min().date(), c.index.max().date(), len(c))
df = pd.concat(out, axis=1).sort_index(); df.index.name = "month"
df.to_csv("research/commod_monthly.csv", float_format="%.6g")
