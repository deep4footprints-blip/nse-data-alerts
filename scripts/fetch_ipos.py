#!/usr/bin/env python3
"""Open mainboard IPOs with live consolidated (NSE + BSE) subscription by category, for the Dhruva app's IPO card.

Writes data/app/ipos.json. Source: NSE's public IPO pages (current issues, then each issue's detail: category-wise bids,
bid lot, price band). Mainboard only (series EQ): SME issues, InvITs and REITs are left out. Issues that closed in the
last 7 days stay in the file with their final figures so the app can remind you on listing day.
"""
import datetime as dt
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "app" / "ipos.json"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/market-data/all-upcoming-issues-ipo",
}


def iso(s):
    try:
        return dt.datetime.strptime((s or "").strip(), "%d-%b-%Y").date().isoformat()
    except Exception:
        return None


def num(x):
    try:
        v = float(str(x).replace(",", "").strip())
        return v if v == v else None
    except Exception:
        return None


def get(s, url):
    for i in range(4):
        r = s.get(url, timeout=40)
        if r.status_code == 200:
            return r.json()
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"{url} -> HTTP {r.status_code}")


def categories(rows):
    """Times subscribed per category from NSE's consolidated category table."""
    out = {}
    for r in rows or []:
        c, t = (r.get("category") or ""), num(r.get("noOfTotalMeant"))
        if t is None:
            continue
        if c.startswith("Qualified Institutional"):
            out["qib"] = t
        elif c == "Non Institutional Investors":
            out["nii"] = t
        elif "more than Ten Lakh" in c:
            out["bnii"] = t
        elif "Two Lakh" in c:
            out["snii"] = t
        elif c.startswith("Retail Individual"):
            out["rii"] = t
        elif c.startswith("Employee"):
            out["emp"] = t
        elif c == "Total":
            out["sub"] = t
    return out


def main():
    s = requests.Session()
    s.headers.update(HEADERS)
    for u in ("https://www.nseindia.com", "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"):
        try:
            s.get(u, timeout=20)
        except requests.RequestException:
            pass
    cur = get(s, "https://www.nseindia.com/api/ipo-current-issue")
    cur = cur if isinstance(cur, list) else cur.get("data", [])
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    ipos = {}
    for x in cur:
        if (x.get("series") or "").upper() != "EQ":
            continue
        sym = (x.get("symbol") or "").strip()
        band = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", (x.get("issuePrice") or "").replace(",", ""))]
        o = {"sym": sym, "name": (x.get("companyName") or sym).strip(), "start": iso(x.get("issueStartDate")),
             "end": iso(x.get("issueEndDate")), "lo": band[0] if band else None, "hi": band[-1] if band else None,
             "shares": num(x.get("issueSize")), "type": x.get("issueType"), "sub": num(x.get("noOfTotalMeantcons")) or num(x.get("noOfTime"))}
        try:
            det = get(s, f"https://www.nseindia.com/api/ipo-detail?symbol={sym}&series=EQ")
            o.update(categories((det.get("activeCat") or {}).get("dataList")))
            o["upd"] = ((det.get("activeCat") or {}).get("updateTime") or "").replace("Updated as on ", "")
            for r in (det.get("issueInfo") or {}).get("dataList") or []:
                if (r.get("title") or "").strip() == "Bid Lot":
                    m = re.search(r"([\d,]+)", r.get("value") or "")
                    if m:
                        o["lot"] = int(m.group(1).replace(",", ""))
        except Exception as e:  # keep the issue with its total figure
            print("detail failed", sym, e)
        if o["hi"] and o["shares"]:
            o["sizeCr"] = round(o["hi"] * o["shares"] / 1e7, 1)
        ipos[sym] = o
        time.sleep(0.8)
    # keep issues that closed in the last 7 days (final figures) from the previous file
    try:
        old = json.loads(OUT.read_text())
        cut = (now.date() - dt.timedelta(days=7)).isoformat()
        for o in old.get("ipos", []):
            if o["sym"] not in ipos and (o.get("end") or "") >= cut:
                ipos[o["sym"]] = o
    except Exception:
        pass
    rows = sorted(ipos.values(), key=lambda o: (o.get("end") or "", o["sym"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"built": now.isoformat(timespec="minutes"), "ipos": rows}, indent=1))
    for o in rows:
        print(o["sym"], o.get("end"), "sub", o.get("sub"), "rii", o.get("rii"), "lot", o.get("lot"), "size", o.get("sizeCr"))


if __name__ == "__main__":
    main()
