#!/usr/bin/env python3
"""Upcoming and recent share buybacks (equities) from NSE's corporate actions, for the Dhruva app's buyback desk.

Writes data/app/buybacks.json: every equity buyback with a record date from 60 days ago to 150 days ahead.
NSE's feed gives the symbol, company and record date; the offer price and the small-shareholder entitlement ratio are
in the offer documents, so the app asks for those two numbers.
"""
import datetime as dt
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "app" / "buybacks.json"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/companies-listing/corporate-filings-actions",
}
SKIP = re.compile(r"bond|debenture|interest|ncd|redemption", re.I)


def iso(s):
    try:
        return dt.datetime.strptime(s.strip(), "%d-%b-%Y").date().isoformat()
    except Exception:
        return None


def main():
    s = requests.Session()
    s.headers.update(HEADERS)
    for u in ("https://www.nseindia.com", "https://www.nseindia.com/companies-listing/corporate-filings-actions"):
        s.get(u, timeout=20)
    today = dt.date.today()
    url = ("https://www.nseindia.com/api/corporates-corporateActions?index=equities"
           f"&from_date={today - dt.timedelta(days=60):%d-%m-%Y}&to_date={today + dt.timedelta(days=150):%d-%m-%Y}")
    for i in range(4):
        r = s.get(url, timeout=40)
        if r.status_code == 200:
            break
        time.sleep(3 * (i + 1))
    else:
        raise SystemExit(f"FAIL {url} -> HTTP {r.status_code}: {r.text[:200]!r}")
    data = r.json()
    data = data if isinstance(data, list) else data.get("data", [])
    offers, seen = [], set()
    for x in data:
        subj = (x.get("subject") or "").strip()
        if not re.search(r"buy\s*-?\s*back", subj, re.I) or SKIP.search(subj):
            continue
        rec = iso(x.get("recDate") or "") or iso(x.get("exDate") or "")
        if not rec or x.get("series") not in (None, "EQ", "BE", "-"):
            continue
        k = (x.get("symbol"), rec)
        if k in seen:
            continue
        seen.add(k)
        offers.append({"sym": x.get("symbol"), "name": x.get("comp"), "isin": x.get("isin"), "rec": rec,
                       "ex": iso(x.get("exDate") or ""), "subject": subj})
    offers.sort(key=lambda o: o["rec"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"built": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "offers": offers}, indent=1))
    print(f"{len(data)} corporate actions, {len(offers)} buybacks -> {OUT}")
    for o in offers:
        print(" ", o["rec"], o["sym"], o["subject"])


if __name__ == "__main__":
    main()
