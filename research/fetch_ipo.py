#!/usr/bin/env python3
"""Mainboard IPO subscription and listing-day history (chittorgarh report 98), every year 2010-2026, via the JSON the
report page itself loads. Writes research/ipo_chittorgarh.json (list of rows as published)."""
import json, re, time, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "application/json, text/plain, */*", "Origin": "https://www.chittorgarh.com", "Referer": "https://www.chittorgarh.com/"}
BASES = ["https://webnodejs.chittorgarh.com/", "https://alphanodejs.chittorgarh.com/", "https://www.chittorgarh.com/"]
def param(blob, k):
    m = re.search(r'\\"' + k + r'\\":\\?"?([^,\\"}]*)', blob); return m.group(1) if m else None
rows = []; base_ok = None
for y in range(2010, 2027):
    page = requests.get(f"https://www.chittorgarh.com/report/ipo-subscription-listing-details/98/mainboard/all/?year={y}", headers=H, timeout=40).text
    blob = "".join(re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', page, re.S))
    p = {k: param(blob, k) for k in ["currentMonth", "currentYear", "financialYear", "currentSort", "version", "currentPage"]}
    if y == 2010: print("params seen", p, flush=True)
    month, fy, ver = p["currentMonth"] or "0", p["financialYear"] or "0", p["version"] or ""
    got = False
    for base in ([base_ok] if base_ok else BASES):
        for pg in range(1, 6):
            url = f"{base}cloud/report/data-read/98/{pg}/{month}/{y}/{fy}/0/mainboard/all?search=&v={ver}"
            try: r = requests.get(url, headers=H, timeout=40); j = r.json()
            except Exception as e: print("fail", url, str(e)[:80], flush=True); break
            data = j.get("reportTableData") or []
            if pg == 1: print(y, base, "status", r.status_code, "msg", j.get("msg"), "rows", len(data), flush=True)
            if not data: break
            for d in data: d["_year"] = y
            rows += data; got = True; base_ok = base
            if len(data) < 50: break
            time.sleep(1)
        if got: break
    if y == 2010 and rows: print("columns", list(rows[0].keys()), flush=True)
    time.sleep(1.5)
json.dump(rows, open("research/ipo_chittorgarh.json", "w"))
print("total rows", len(rows), flush=True)
