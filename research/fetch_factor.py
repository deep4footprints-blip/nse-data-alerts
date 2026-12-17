#!/usr/bin/env python3
"""Total-return history of NSE factor indices (value, momentum, quality, low volatility, dividend) for research.
Primary: niftyindices.com total-return API, one calendar year per call (back-calculated values before launch).
Writes research/factor_tri.csv (date, index, tri)."""
import json, time, datetime as dt, requests
NAMES = ["NIFTY 500", "NIFTY500 VALUE 50", "NIFTY200 VALUE 30", "NIFTY50 VALUE 20", "NIFTY500 MOMENTUM 50", "NIFTY200 MOMENTUM 30",
         "NIFTY200 QUALITY 30", "NIFTY100 LOW VOLATILITY 30", "NIFTY DIVIDEND OPPORTUNITIES 50", "NIFTY ALPHA 50", "NIFTY MIDCAP150 MOMENTUM 50"]
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
                  "Content-Type": "application/json; charset=UTF-8", "Accept": "application/json, text/javascript, */*; q=0.01",
                  "Origin": "https://www.niftyindices.com", "Referer": "https://www.niftyindices.com/reports/historical-data", "X-Requested-With": "XMLHttpRequest"})
try: S.get("https://www.niftyindices.com/reports/historical-data", timeout=30)
except Exception as e: print("warm-up failed", e)
rows = []
for name in NAMES:
    got = 0
    for y in range(2005, dt.date.today().year + 1):
        a, b = f"01-Jan-{y}", f"31-Dec-{y}"
        body = {"cinfo": json.dumps({"name": name, "startDate": a, "endDate": b, "indexName": name}).replace('"', "'")}
        for t in range(3):
            try:
                r = S.post("https://www.niftyindices.com/Backpage.aspx/getTotalReturnIndexString", data=json.dumps(body), timeout=40)
                d = json.loads(r.json()["d"])
                for x in d:
                    dd = x.get("Date") or x.get("HistoricalDate"); v = x.get("TotalReturnsIndex") or x.get("TotalReturnIndex")
                    if dd and v not in (None, "-", ""): rows.append([dt.datetime.strptime(dd.strip(), "%d %b %Y").date().isoformat(), name, float(v)]); got += 1
                break
            except Exception as e:
                if t == 2: print("fail", name, y, str(e)[:120])
                time.sleep(3 + 3 * t)
        time.sleep(0.5)
    print(name, "rows", got)
with open("research/factor_tri.csv", "w") as f:
    f.write("date,index,tri\n"); [f.write(f"{a},{b},{c}\n") for a, b, c in rows]
print("total", len(rows))
