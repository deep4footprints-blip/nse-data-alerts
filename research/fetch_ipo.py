#!/usr/bin/env python3
"""Mainboard IPO subscription and listing-day history (chittorgarh report 98), every year 2010-2026, via the JSON the
report page itself loads. Writes research/ipo_chittorgarh.json (list of rows as published)."""
import json, re, time, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "application/json, text/plain, */*", "Origin": "https://www.chittorgarh.com", "Referer": "https://www.chittorgarh.com/"}
BASES = ["https://webnodejs.chittorgarh.com/", "https://alphanodejs.chittorgarh.com/", "https://www.chittorgarh.com/"]
def param(blob, k):
    m = re.search(r'\\"' + k + r'\\":\\?"?([^,\\"}]*)', blob); return m.group(1) if m else None
rows = []; seen = set(); base = "https://webnodejs.chittorgarh.com/"
page = requests.get("https://www.chittorgarh.com/report/ipo-subscription-listing-details/98/mainboard/all/?year=2024", headers=H, timeout=40).text
blob = "".join(re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', page, re.S)); fy, ver = param(blob, "financialYear") or "0", param(blob, "version") or ""
for y in range(2010, 2027):
    n0 = len(rows)
    for m in range(1, 13):
        url = f"{base}cloud/report/data-read/98/1/{m}/{y}/{fy}/0/mainboard/all?search=&v={ver}"
        try: j = requests.get(url, headers=H, timeout=40).json()
        except Exception as e: print("fail", y, m, str(e)[:80], flush=True); continue
        for d in j.get("reportTableData") or []:
            k = d.get("~id") or (d.get("Company"), d.get("Listing Date"))
            if k in seen: continue
            seen.add(k); d["_year"] = y; rows.append(d)
        time.sleep(0.6)
    print(y, "rows", len(rows) - n0, flush=True)
json.dump(rows, open("research/ipo_chittorgarh.json", "w"))
print("total rows", len(rows), flush=True)
