#!/usr/bin/env python3
"""Month-end closes and dividend yields of every NSE index, Apr 2005 – today, from NSE's daily ind_close_all files (research only).
Writes research/ind_monthly.csv: month, index, date, close, pe, divyield."""
import calendar, csv, datetime as dt, io, time, urllib.request, urllib.error
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "*/*", "Referer": "https://www.nseindia.com/"}
def get(u):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40) as r: return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 + 3 * a)
        except Exception: time.sleep(2 + 3 * a)
    return None
rows, miss = [], []
y, m = 2005, 4; today = dt.date.today()
while (y, m) <= (today.year, today.month):
    last = dt.date(y, m, calendar.monthrange(y, m)[1]); got = None
    for back in range(0, 10):
        d = last - dt.timedelta(days=back)
        if d > today or d.weekday() >= 5: continue
        t = get(f"https://nsearchives.nseindia.com/content/indices/ind_close_all_{d.day:02d}{d.month:02d}{d.year}.csv")
        if t and len(t) > 200: got = (d, t); break
    if got:
        d, t = got; n = 0
        for rec in csv.reader(io.StringIO(t)):
            if len(rec) < 6 or rec[0].lower().startswith("index name"): continue
            rows.append([f"{y}-{m:02d}", rec[0].strip(), d.isoformat(), rec[5].strip(), rec[10].strip() if len(rec) > 10 else "", rec[12].strip() if len(rec) > 12 else ""]); n += 1
        print(y, m, d, n, flush=True)
    else: miss.append(f"{y}-{m:02d}"); print(y, m, "MISSING", flush=True)
    m += 1
    if m > 12: y, m = y + 1, 1
with open("research/ind_monthly.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["month", "index", "date", "close", "pe", "divyield"]); w.writerows(rows)
print("rows", len(rows), "missing months:", miss)
