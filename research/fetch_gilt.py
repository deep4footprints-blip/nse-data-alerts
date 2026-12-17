#!/usr/bin/env python3
"""NAV histories of long-running gilt (government bond) mutual funds, growth option, from mfapi.in (AMFI data), for research."""
import json, time, urllib.request
UA = {"User-Agent": "Mozilla/5.0"}
def get(u):
    for a in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: return json.loads(r.read())
        except Exception as e:
            print("retry", u, e); time.sleep(3 + 3 * a)
    return None
cands = get("https://api.mfapi.in/mf/search?q=gilt") or []
cands = [c for c in cands if "growth" in c["schemeName"].lower() and "direct" not in c["schemeName"].lower() and "bonus" not in c["schemeName"].lower()]
print(len(cands), "regular growth gilt schemes")
out = {}
for c in cands[:40]:
    j = get(f"https://api.mfapi.in/mf/{c['schemeCode']}")
    if not j or not j.get("data"): continue
    data = j["data"]; first = data[-1]["date"]
    print(c["schemeCode"], c["schemeName"][:70], "from", first, len(data))
    if int(first[-4:]) <= 2007:
        out[c["schemeName"]] = [[x["date"], x["nav"]] for x in data]
json.dump(out, open("research/gilt_nav.json", "w"))
print("kept", len(out))
