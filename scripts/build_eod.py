#!/usr/bin/env python3
"""data/app/eod.json: NSE's own figures for the last few sessions, straight from the bhavcopy, for the app's
"today" numbers. Per symbol (EQ and BE series, ETFs included): [prev_close, open, high, low, close, volume].
PREV_CLOSE is NSE's previous close for that day (adjusted by NSE on a split or bonus ex-date), so close vs
prev_close is the official day move with no dependence on the app's stored history."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DAILY = ROOT / "data" / "daily"
OUT = ROOT / "data" / "app" / "eod.json"
KEEP = 4


def main() -> None:
    files = sorted(DAILY.glob("*.parquet"))[-KEEP:]
    days = []
    for f in files:
        df = pd.read_parquet(f)
        df = df[df.series.isin(["EQ", "BE"]) & (df.close > 0)]
        r = {}
        for row in df.itertuples(index=False):
            r[row.symbol] = [round(float(row.prev_close), 2), round(float(row.open), 2), round(float(row.high), 2),
                             round(float(row.low), 2), round(float(row.close), 2), int(row.volume)]
        days.append({"d": f.stem, "r": r})
    OUT.write_text(json.dumps({"built": days[-1]["d"] if days else "", "days": days}, separators=(",", ":")))
    print(f"eod.json: {[d['d'] for d in days]}, {sum(len(d['r']) for d in days)} rows, {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
