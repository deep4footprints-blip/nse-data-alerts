#!/usr/bin/env python3
"""Company filings (NSE corporate announcements, equities) of the last 30 days, for the Dhruva app's Stock news screen.

Writes out/ann.json.gz, published as an asset of the "news" release (not committed: it changes every half hour and would
bloat the repo). Each run starts from the last published file, re-reads the last 3 days and drops what is older than 30 days.
Pure housekeeping (trading-window notices, newspaper copies, share-certificate losses ...) is left out.

Shape: {"v", "built": iso, "from": iso-date, "n": {SYM: company name}, "a": {SYM: [[iso time, subject, text, file], ...newest first]}}
"""
import datetime as dt
import gzip
import json
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "ann.json.gz"
KEEP = 30
VER = 2  # raise it to make the next run re-read everything
FILES = re.compile(r"^https://nsearchives\.nseindia\.(?:com|in)/corporate/")
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/companies-listing/corporate-filings-announcements",
}
ROUTINE = re.compile(r"trading window|newspaper|copy of news|certificate under sebi|depositories and participants|"
                     r"loss of (share )?certificate|duplicate (share )?certificate|issue of duplicate|"
                     r"investor complaints|book closure", re.I)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def when(r):
    for k, f in (("sort_date", "%Y-%m-%d %H:%M:%S"), ("an_dt", "%d-%b-%Y %H:%M:%S"), ("exchdisstime", "%d-%b-%Y %H:%M:%S")):
        try:
            return dt.datetime.strptime((r.get(k) or "").strip(), f).strftime("%Y-%m-%dT%H:%M")
        except ValueError:
            continue
    return None


def clip(s, n=260):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def row(r):
    """(symbol, name, [time, subject, text, file]) or None when it is housekeeping or unreadable."""
    sym, t, subj = (r.get("symbol") or "").strip().upper(), when(r), clip(r.get("desc"), 120)
    if not sym or not t or ROUTINE.search(subj):
        return None
    text = clip(r.get("attchmntText"))
    if ROUTINE.search(text[:160]) and re.match(r"(general )?updates?$|other|shareholder", subj, re.I):
        return None
    f = (r.get("attchmntFile") or "").strip()
    f = FILES.sub("", f) if FILES.match(f) else (f if f.startswith("https://") else "")
    return sym, clip(r.get("sm_name"), 90), [t, subj, text, f]


def merge(old, rows, today):
    """Adds rows to the feed (same symbol, minute and subject = same filing), newest first, older than KEEP days dropped."""
    cut = (today - dt.timedelta(days=KEEP)).isoformat()
    names, a = dict(old.get("n", {})), {k: list(v) for k, v in old.get("a", {}).items()}
    for x in filter(None, map(row, rows)):
        sym, name, it = x
        if name:
            names[sym] = name
        have = a.setdefault(sym, [])
        if not any(h[0] == it[0] and h[1] == it[1] and (h[3] == it[3] or h[2] == it[2]) for h in have):
            have.append(it)
    a = {k: sorted((i for i in v if i[0][:10] >= cut), key=lambda i: i[0], reverse=True) for k, v in a.items()}
    a = {k: v for k, v in sorted(a.items()) if v}
    return {"from": cut, "n": {k: names.get(k, k) for k in a}, "a": a}


def get(s, a, b):
    url = ("https://www.nseindia.com/api/corporate-announcements?index=equities"
           f"&from_date={a:%d-%m-%Y}&to_date={b:%d-%m-%Y}")
    code = None
    for i in range(4):
        try:
            r = s.get(url, timeout=60)
            code = r.status_code
            if code == 200:
                j = r.json()
                return j if isinstance(j, list) else j.get("data", [])
        except (requests.RequestException, ValueError) as e:
            code = e
        time.sleep(3 * (i + 1))
    raise SystemExit(f"FAIL {url} -> {code}")


def main():
    now = dt.datetime.now(IST)
    today, old = now.date(), {}
    if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
        try:
            old = json.loads(gzip.decompress(Path(sys.argv[1]).read_bytes()))
        except Exception as e:  # a broken old file only means a full re-read
            print("old feed unreadable:", e)
    # a gap (the job did not run for a while) is re-read from the last build
    start = today - dt.timedelta(days=KEEP)
    if old.get("v") != VER:
        old = {}
    if old.get("a") and old.get("built"):
        start = max(start, min(today, dt.date.fromisoformat(old["built"][:10])) - dt.timedelta(days=2))
    s = requests.Session()
    s.headers.update(HEADERS)
    for u in ("https://www.nseindia.com", HEADERS["Referer"]):
        try:
            s.get(u, timeout=20)
        except requests.RequestException:
            pass
    rows, d = [], start
    while d <= today:
        e = min(today, d + dt.timedelta(days=2))
        part = get(s, d, e)
        print(d, e, len(part), "announcements")
        rows += part
        d = e + dt.timedelta(days=1)
        time.sleep(1)
    if rows:
        print("fields:", sorted(rows[0]))
    feed = merge(old, rows, today)
    if not feed["a"]:
        raise SystemExit("no filings read: keeping the last published file")
    feed = {"v": VER, "built": now.strftime("%Y-%m-%dT%H:%M+05:30"), **feed}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(gzip.compress(json.dumps(feed, ensure_ascii=False, separators=(",", ":")).encode(), 9))
    print(len(feed["a"]), "companies,", sum(map(len, feed["a"].values())), "filings,", OUT.stat().st_size // 1024, "KB")
    for k in ("GCSL", "SHREEJISPG", "CYIENTDLM"):
        print(k, json.dumps(feed["a"].get(k, [])[:4], ensure_ascii=False))


if __name__ == "__main__":
    main()
