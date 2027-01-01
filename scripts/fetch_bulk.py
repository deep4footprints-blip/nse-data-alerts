"""NSE bulk deals of the last weeks -> data/app/bulk.json, the app's backup when the phone cannot read NSE itself.

{"from": iso, "built": iso, "rows": [[day, symbol, client, bought, sold], ...]}: one row per client, stock and day, complete
from `from` to `built`. Two sources: the report's date-range download (www.nseindia.in), which fills any gap, and the static
bulk.csv of the latest day (nsearchives). bulk.csv is only added when no session is missing between it and `built`.
"""
import csv, datetime as dt, io, json, os, re, sys, time
import requests

OUT = "data/app/bulk.json"
KEEP = 50  # calendar days
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "text/csv,*/*",
      "Referer": "https://www.nseindia.in/report-detail/display-bulk-and-block-deals"}
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def key(name):
    """same client, however its name is written (as clientKey in the app)"""
    return re.sub(r"[^A-Z0-9]", "", re.sub(r"\b(PRIVATE|PVT|LIMITED|LTD|LLP|P)\b", "", name.upper()))


def parse(text):
    rows = list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))
    if not rows or len(rows[0]) < 6 or not rows[0][0].strip().lower().startswith("date"):
        return None
    m = {}
    for r in rows[1:]:
        p = r[0].strip().split("-") if r else []
        if len(r) < 6 or len(p) != 3 or p[1].upper() not in MON:
            continue
        day, sym, name = f"{p[2]}-{MON[p[1].upper()]:02d}-{int(p[0]):02d}", r[1].strip().upper(), r[3].strip()
        x = m.setdefault((day, sym, key(name)), [day, sym, name, 0, 0])
        x[3 if r[4].strip().upper().startswith("B") else 4] += int(float(r[5].replace(",", "") or 0))
    return list(m.values())


def get(url):
    for t in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=45)
            if r.status_code == 200:
                x = parse(r.content.decode("utf-8", "replace"))
                if x is not None:
                    return x
            print(url[:70], "->", r.status_code)
        except requests.RequestException as e:
            print(url[:70], "->", type(e).__name__)
        time.sleep(4 * (t + 1))
    return None


def main():
    today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).date()
    old = json.load(open(OUT)) if os.path.exists(OUT) else {"from": None, "built": None, "rows": []}
    first = today - dt.timedelta(days=KEEP)
    start = max(first, dt.date.fromisoformat(old["built"]) - dt.timedelta(days=5)) if old["built"] else first
    f = lambda d: d.strftime("%d-%m-%Y")
    fresh = get(f"https://www.nseindia.in/api/historicalOR/bulk-block-short-deals?optionType=bulk_deals&from={f(start)}&to={f(today)}&csv=true")
    if fresh is None:
        last = get("https://nsearchives.nseindia.com/content/equities/bulk.csv") or []
        days = {r[0] for r in last}
        if old["built"] and len(days) == 1:
            d, b = dt.date.fromisoformat(next(iter(days))), dt.date.fromisoformat(old["built"])
            gap = sum((b + dt.timedelta(i)).weekday() < 5 for i in range(1, (d - b).days))
            fresh = last if d >= b and gap == 0 else None
    if not fresh:
        print("nothing new"); return
    got = {r[0] for r in fresh}
    rows = [r for r in old["rows"] if r[0] not in got and r[0] >= first.isoformat()] + fresh
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    out = {"from": max(first.isoformat(), old["from"] or start.isoformat()), "built": max(got | {old["built"] or ""}), "rows": rows}
    if out == old:
        print("unchanged"); return
    with open(OUT, "w") as h:
        h.write('{"from":"%s","built":"%s","rows":[\n' % (out["from"], out["built"]) + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]}\n")
    print("rows", len(rows), "days", len({r[0] for r in rows}), out["from"], "to", out["built"])


if __name__ == "__main__":
    sys.exit(main())
