#!/usr/bin/env python3
"""Two app bundles from NSE's own files, for checking and repairing the app's stored history:

  data/app/closes.json.gz  split/bonus-adjusted daily closes (bhavcopy, EQ/BE incl. ETFs) for the last 520 sessions,
                           every symbol that traded in the last 30 sessions. Format:
                           {"built": iso, "days": [day numbers], "enc": "delta", "s": {SYM: [change of close × 100 from the previous traded close, null = no trade]}}
  data/app/idx.json        NSE index closes and NSE's own day change for the same sessions (ind_close_all), for the
                           indices the app uses as benchmarks: {"built", "days", "c": {key: [close]}, "chg": {key: [%]}}
Day numbers are days since 1970-01-01 (the app's convention)."""
import csv, gzip, json, sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prices import load_adjusted  # noqa: E402

OUT = ROOT / "data" / "app"
N = 520
IDX = {"n50": "Nifty 50", "n500": "Nifty 500", "mid150": "Nifty Midcap 150", "small250": "Nifty Smallcap 250",
       "micro250": "Nifty Microcap 250", "fmcg": "Nifty FMCG", "bank": "Nifty Bank", "next50": "Nifty Next 50",
       "mid100": "Nifty Midcap 100", "small100": "Nifty Smallcap 100"}


def main():
    files = sorted((ROOT / "data" / "daily").glob("*.parquet"))[-N:]
    start = files[0].stem
    df = load_adjusted(start=start)
    days = sorted(df["date"].unique())
    dn = [int(pd.Timestamp(d).value // 86400_000_000_000) for d in days]
    pos = {pd.Timestamp(d): i for i, d in enumerate(days)}
    recent = set(df[df["date"] >= days[-30]]["symbol"])
    s = {}
    for sym, g in df[df["symbol"].isin(recent)].groupby("symbol"):
        arr = np.zeros(len(days), dtype=np.int64)
        for d, c in zip(g["date"], g["close"]):
            if c and c > 0:
                arr[pos[pd.Timestamp(d)]] = int(round(float(c) * 100))
        last, enc = 0, []
        for v in arr.tolist():  # deltas from the previous traded close (paise); None = no trade that day
            if v == 0:
                enc.append(None)
            else:
                enc.append(v - last); last = v
        s[sym] = enc
    built = str(pd.Timestamp(days[-1]).date())
    raw = json.dumps({"built": built, "days": dn, "enc": "delta", "s": s}, separators=(",", ":")).encode()
    (OUT / "closes.json.gz").write_bytes(gzip.compress(raw, 9))
    print(f"closes.json.gz: {len(s)} symbols × {len(days)} sessions, {len(raw)//1024} KB raw, {(OUT / 'closes.json.gz').stat().st_size//1024} KB gz")

    rows = []
    for f in sorted((ROOT / "data" / "indices").glob("*.csv")):
        with open(f) as fh:
            rows += list(csv.DictReader(fh))
    by = {}
    for r in rows:
        by.setdefault(r["index"].strip().lower(), {})[r["date"]] = (float(r["close"]), float(r["chg_pct"]) if r["chg_pct"] not in ("", "None") else None)
    iso = [str(pd.Timestamp(d).date()) for d in days]
    c, chg = {}, {}
    for k, name in IDX.items():
        m = by.get(name.lower(), {})
        if not m:
            continue
        c[k] = [m[d][0] if d in m else None for d in iso]
        chg[k] = [m[d][1] if d in m else None for d in iso]
    (OUT / "idx.json").write_text(json.dumps({"built": built, "days": dn, "c": c, "chg": chg}, separators=(",", ":")))
    print(f"idx.json: {list(c)} with {sum(v is not None for v in (c.get('n500') or []))} Nifty 500 days")


if __name__ == "__main__":
    main()
