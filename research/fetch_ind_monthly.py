#!/usr/bin/env python3
"""Month-end closes and dividend yields of every NSE index, Apr 2005 – today, from NSE's daily ind_close_all files (research only).
Writes research/ind_monthly.csv: month, index, date, close, divyield."""
import calendar, datetime as dt, io, sys, time
import pandas as pd, requests
sys.path.insert(0, "scripts")
from fetch_bhavcopy import HEADERS
URLS = ["https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv",
        "https://archives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv"]
s = requests.Session(); s.headers.update(HEADERS)
try: s.get("https://www.nseindia.com", timeout=20)
except Exception: pass
rows, miss = [], []
y, m = 2005, 4
today = dt.date.today()
while (y, m) <= (today.year, today.month):
    last = dt.date(y, m, calendar.monthrange(y, m)[1]); got = None
    for back in range(0, 10):
        d = last - dt.timedelta(days=back)
        if d > today or d.weekday() >= 5: continue
        for u in URLS:
            try:
                r = s.get(u.format(d=d), timeout=30)
                if r.status_code == 200 and b"Index Name" in r.content[:300]:
                    got = (d, r.text); break
            except requests.RequestException: pass
            time.sleep(0.3)
        if got: break
    if got:
        d, txt = got; df = pd.read_csv(io.StringIO(txt)); df.columns = [c.strip() for c in df.columns]
        cl = next(c for c in df.columns if c.lower().startswith("closing")); dy = next((c for c in df.columns if "div" in c.lower()), None)
        for _, x in df.iterrows():
            rows.append({"month": f"{y}-{m:02d}", "index": str(x["Index Name"]).strip(), "date": d.isoformat(), "close": pd.to_numeric(x[cl], errors="coerce"), "divyield": pd.to_numeric(x[dy], errors="coerce") if dy else None})
        print(y, m, d, len(df), flush=True)
    else:
        miss.append(f"{y}-{m:02d}"); print(y, m, "MISSING", flush=True)
    m += 1
    if m > 12: y, m = y + 1, 1
pd.DataFrame(rows).to_csv("research/ind_monthly.csv", index=False)
print("missing months:", miss)
