#!/usr/bin/env python3
"""Mainboard IPO history for research: subscription and listing-day details (chittorgarh.com) and grey-market premium vs
listing (investorgain.com), one page per year. Writes research/ipo_chittorgarh.csv and research/ipo_gmp.csv with the
tables as published, plus the column names to the log."""
import io, time, requests, pandas as pd
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
def tables(url):
    for a in range(3):
        try:
            r = requests.get(url, headers=H, timeout=40)
            if r.status_code != 200: print("HTTP", r.status_code, url, flush=True); time.sleep(3); continue
            try: return pd.read_html(io.StringIO(r.text))
            except ValueError: print("no tables", url, len(r.text), flush=True); return []
        except Exception as e: print("err", url, str(e)[:100], flush=True); time.sleep(3 + 3 * a)
    return []
out = []
for y in range(2010, 2027):
    for url in (f"https://www.chittorgarh.com/report/ipo_report_listing_day_gain/98/mainboard/?year={y}", f"https://www.chittorgarh.com/report/ipo-subscription-listing-details/98/mainboard/all/?year={y}"):
        ts = tables(url); big = [t for t in ts if len(t) >= 3]
        if big:
            t = max(big, key=len); t["year"] = y; t["src"] = url; out.append(t); print(y, "chittorgarh", len(t), list(t.columns)[:14], flush=True); break
    time.sleep(1.5)
if out: pd.concat(out, ignore_index=True).to_csv("research/ipo_chittorgarh.csv", index=False)
g = []
for y in range(2017, 2027):
    ts = tables(f"https://www.investorgain.com/report/ipo-gmp-performance-tracker/377/all/?year={y}"); big = [t for t in ts if len(t) >= 3]
    if big: t = max(big, key=len); t["year"] = y; g.append(t); print(y, "gmp", len(t), list(t.columns)[:14], flush=True)
    time.sleep(1.5)
if g: pd.concat(g, ignore_index=True).to_csv("research/ipo_gmp.csv", index=False)
print("done", sum(len(t) for t in out), sum(len(t) for t in g), flush=True)
