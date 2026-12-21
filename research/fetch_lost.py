#!/usr/bin/env python3
"""Month-end closes of markets that had lost decades (research only): Nikkei 225, Shanghai Composite, Hang Seng. Writes research/lost_monthly.csv."""
import pandas as pd
import yfinance as yf
T = {"NIKKEI": "^N225", "SHANGHAI": "000001.SS", "HANGSENG": "^HSI"}
out = []
for k, t in T.items():
    d = yf.download(t, start="1965-01-01", interval="1mo", progress=False, auto_adjust=False)
    if d.empty: print("EMPTY", t); continue
    c = d["Close"]; c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    out.append(c.rename(k)); print(k, c.index.min().date(), c.index.max().date(), len(c))
df = pd.concat(out, axis=1).sort_index(); df.index.name = "month"
df.to_csv("research/lost_monthly.csv", float_format="%.6g")
