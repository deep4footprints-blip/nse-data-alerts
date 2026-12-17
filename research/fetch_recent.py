#!/usr/bin/env python3
"""NSE daily equity price files (UDiFF bhavcopy) and index closes for a short date range, for research.
Usage: fetch_recent.py 2026-12-07 2026-12-17  -> research/recent_eq.csv, research/recent_idx.csv"""
import csv, io, sys, time, zipfile, datetime as dt, urllib.request, urllib.error
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "*/*", "Referer": "https://www.nseindia.com/"}
def get(u, binary=False):
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40) as r: b = r.read(); return b if binary else b.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 + 3 * a)
        except Exception: time.sleep(2 + 3 * a)
    return None
a, b = (dt.date.fromisoformat(x) for x in sys.argv[1:3])
eq, ix = [], []
d = a
while d <= b:
    if d.weekday() < 5:
        z = get(f"https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip", True)
        if z:
            zf = zipfile.ZipFile(io.BytesIO(z)); txt = zf.read(zf.namelist()[0]).decode("utf-8", "replace")
            n = 0
            for r in csv.DictReader(io.StringIO(txt)):
                if r.get("SctySrs") not in ("EQ", "BE", "BZ", "SM", "ST"): continue
                eq.append([d.isoformat(), r["TckrSymb"], r["SctySrs"], r["OpnPric"], r["HghPric"], r["LwPric"], r["ClsPric"], r.get("PrvsClsgPric", ""), r.get("TtlTradgVol", ""), r.get("TtlTrfVal", ""), r.get("ISIN", "")]); n += 1
            print(d, "equities", n, flush=True)
        else: print(d, "no bhavcopy", flush=True)
        t = get(f"https://nsearchives.nseindia.com/content/indices/ind_close_all_{d.day:02d}{d.month:02d}{d.year}.csv")
        if t:
            for rec in csv.reader(io.StringIO(t)):
                if len(rec) >= 6 and not rec[0].lower().startswith("index name"): ix.append([d.isoformat(), rec[0].strip(), rec[2].strip(), rec[3].strip(), rec[4].strip(), rec[5].strip()])
    d += dt.timedelta(days=1)
with open("research/recent_eq.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["date", "symbol", "series", "open", "high", "low", "close", "prevclose", "qty", "value", "isin"]); w.writerows(eq)
with open("research/recent_idx.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["date", "index", "open", "high", "low", "close"]); w.writerows(ix)
print("rows", len(eq), len(ix))
