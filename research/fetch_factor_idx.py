#!/usr/bin/env python3
"""Month-end closes of NSE factor indices (value, momentum, quality, low volatility, dividend, broad) from the daily
ind_close_all files, Dec 2018 onward, for research. Writes research/factor_monthly.csv (date, index, close)."""
import csv, io, sys, time, datetime as dt, urllib.request, urllib.error
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Referer": "https://www.nseindia.com/"}
KEY = ("value", "momentum", "quality", "low volatility", "dividend", "alpha", "nifty 500", "nifty 50", "nifty midcap 150", "nifty smallcap 250")
def get(u):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as r: return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2)
        except Exception:
            time.sleep(2)
    return None
rows = []; d0 = dt.date(2018, 12, 1)
while d0 <= dt.date.today():
    nm = (d0.replace(day=28) + dt.timedelta(days=4)).replace(day=1); d = nm - dt.timedelta(days=1); ok = False
    for back in range(8):
        x = d - dt.timedelta(days=back)
        if x.weekday() >= 5 or x > dt.date.today(): continue
        txt = get(f"https://nsearchives.nseindia.com/content/indices/ind_close_all_{x.day:02d}{x.month:02d}{x.year}.csv") or get(f"https://archives.nseindia.com/content/indices/ind_close_all_{x.day:02d}{x.month:02d}{x.year}.csv")
        if not txt: continue
        for rec in csv.reader(io.StringIO(txt)):
            if len(rec) >= 6 and any(k in rec[0].lower() for k in KEY): rows.append([x.isoformat(), rec[0].strip(), rec[5].strip()])
        ok = True; break
    print(d0.strftime("%Y-%m"), "ok" if ok else "MISSING", flush=True)
    d0 = nm
with open("research/factor_monthly.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "index", "close"]); w.writerows(rows)
print("rows", len(rows), flush=True)
