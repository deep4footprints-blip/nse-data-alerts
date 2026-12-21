#!/usr/bin/env python3
"""Daily closes of every NSE index from NSE's ind_close_all files, one CSV per year in data/indices/.
Idempotent: only sessions (the days in data/daily) missing from the files are fetched. Columns:
date, index, open, high, low, close, chg_pct (NSE's own day change)."""
import argparse, csv, io, time, datetime as dt, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "indices"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Referer": "https://www.nseindia.com/"}


def get(u):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (a + 1))
        except Exception:
            time.sleep(2 * (a + 1))
    return None


def num(s):
    try:
        return float(str(s).replace(",", "").strip())
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=560, help="sessions back to cover")
    ap.add_argument("--max-minutes", type=float, default=25)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    sessions = sorted(dt.date.fromisoformat(p.stem) for p in (ROOT / "data" / "daily").glob("*.parquet"))[-a.days:]
    have = set()
    for f in OUT.glob("*.csv"):
        with open(f) as fh:
            for r in csv.DictReader(fh):
                have.add(r["date"])
    todo = [d for d in sessions if d.isoformat() not in have]
    print(f"{len(sessions)} sessions, {len(todo)} to fetch", flush=True)
    t0, rows_by_year = time.time(), {}
    for d in todo:
        if time.time() - t0 > a.max_minutes * 60:
            print("time limit; the rest next run", flush=True)
            break
        name = f"ind_close_all_{d.day:02d}{d.month:02d}{d.year}.csv"
        txt = get(f"https://nsearchives.nseindia.com/content/indices/{name}") or get(f"https://archives.nseindia.com/content/indices/{name}")
        if not txt:
            print(d, "missing", flush=True)
            continue
        n = 0
        for rec in csv.DictReader(io.StringIO(txt)):
            rec = {k.strip(): v for k, v in rec.items() if k}
            nm, c = (rec.get("Index Name") or "").strip(), num(rec.get("Closing Index Value"))
            if not nm or not c:
                continue
            rows_by_year.setdefault(d.year, []).append([d.isoformat(), nm, num(rec.get("Open Index Value")), num(rec.get("High Index Value")), num(rec.get("Low Index Value")), c, num(rec.get("Change(%)"))])
            n += 1
        print(d, n, flush=True)
        time.sleep(0.3)
    for y, rows in rows_by_year.items():
        f = OUT / f"{y}.csv"
        new = not f.exists()
        with open(f, "a", newline="") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["date", "index", "open", "high", "low", "close", "chg_pct"])
            w.writerows(rows)
    # keep each file sorted
    for f in OUT.glob("*.csv"):
        with open(f) as fh:
            rd = list(csv.reader(fh))
        hdr, body = rd[0], sorted({tuple(r) for r in rd[1:]}, key=lambda r: (r[0], r[1]))
        with open(f, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(hdr); w.writerows(body)


if __name__ == "__main__":
    main()
