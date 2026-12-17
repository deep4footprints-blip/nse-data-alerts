#!/usr/bin/env python3
"""Month-end values of NSE's G-Sec total-return indices (2012 onward) and India's 10-year yield (FRED, monthly) for research."""
import csv, io, time, datetime as dt, urllib.request, urllib.error
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Referer": "https://www.nseindia.com/"}
KEEP = ("g-sec", "gsec", "g sec")
def get(u, t=40, tries=5):
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r: return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 + 3 * a)
        except Exception:
            time.sleep(2 + 3 * a)
    return None
rows = []
d0 = dt.date(2012, 1, 1)
while d0 <= dt.date.today():
    nm = (d0.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    d = nm - dt.timedelta(days=1); got = False
    for back in range(10):  # last trading day of the month
        x = d - dt.timedelta(days=back)
        if x.weekday() >= 5: continue
        for host in ("archives.nseindia.com", "nsearchives.nseindia.com"):
            txt = get(f"https://{host}/content/indices/ind_close_all_{x.day:02d}{x.month:02d}{x.year}.csv")
            if txt: break
        if not txt: continue
        for rec in csv.reader(io.StringIO(txt)):
            if len(rec) >= 6 and any(k in rec[0].lower() for k in KEEP): rows.append([x.isoformat(), rec[0].strip(), rec[5].strip()])
        got = True; break
    print(d0.strftime("%Y-%m"), "ok" if got else "MISSING")
    d0 = nm
with open("research/gsec_monthly.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "index", "close"]); w.writerows(rows)
print("gsec rows", len(rows))
# India 10-year government bond yield, monthly (OECD via FRED)
txt = None
for u in ("https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDIRLTLT01STM", "https://fred.stlouisfed.org/series/INDIRLTLT01STM/downloaddata/INDIRLTLT01STM.csv"):
    txt = get(u, t=180, tries=4)
    if txt and "INDIRLTLT01STM" in txt or (txt and txt.count("\n") > 100): break
if txt:
    open("research/in10y_monthly.csv", "w").write(txt); print("in10y lines", txt.count("\n"))
else:
    print("in10y FAILED")
