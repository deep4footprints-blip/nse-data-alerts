#!/usr/bin/env python3
"""Open and upcoming IPOs with live subscription from NSE, for the Dhruva app's IPO card. (probe version: dumps raw)"""
import json, time
from pathlib import Path
import requests
ROOT = Path(__file__).resolve().parents[1]
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"}
s = requests.Session(); s.headers.update(H)
for u in ("https://www.nseindia.com", "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"): s.get(u, timeout=20)
out = {}
def get(u):
    for i in range(3):
        r = s.get(u, timeout=40)
        if r.status_code == 200:
            try: return r.json()
            except Exception: return {"_text": r.text[:500]}
        time.sleep(3)
    return {"_status": r.status_code}
cur = get("https://www.nseindia.com/api/ipo-current-issue"); out["current"] = cur
out["upcoming"] = get("https://www.nseindia.com/api/all-upcoming-issues?category=ipo")
rows = cur if isinstance(cur, list) else cur.get("data", []) if isinstance(cur, dict) else []
for x in rows[:6]:
    sym = x.get("symbol"); ser = x.get("series", "EQ")
    out["cat_" + sym] = get(f"https://www.nseindia.com/api/ipo-active-category?symbol={sym}")
    out["det_" + sym] = get(f"https://www.nseindia.com/api/ipo-detail?symbol={sym}&series={ser}")
json.dump(out, open(ROOT / "research" / "ipo_nse_raw.json", "w"), indent=1)
print(json.dumps(out)[:3000])
