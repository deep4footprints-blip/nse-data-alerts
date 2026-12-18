import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
r = requests.get("https://www.chittorgarh.com/report/ipo-subscription-listing-details/98/mainboard/all/?year=2024", headers=H, timeout=40)
t = r.text
for m in sorted(set(re.findall(r"https?://[a-z0-9.\-]*chittorgarh[a-z0-9.\-]*/[^\"'\s<>]{0,160}", t)))[:60]: print("URL", m)
for m in sorted(set(re.findall(r"[\"'](/[^\"'\s]*(?:data|api|report)[^\"'\s]{0,140})[\"']", t)))[:60]: print("PATH", m)
i = t.find("data-read"); print("data-read at", i, t[max(0, i - 300): i + 300] if i >= 0 else "")
for cand in ["https://webnodejs.chittorgarh.com/cloud/report/data-read/98/1/12/2024/2024-25/0/mainboard/0?search=&v=1",
             "https://webnodejs.chittorgarh.com/cloud/report/data-read/98/1/0/2024/2024-25/0/mainboard/0?search=&v=1",
             "https://webnodejs.chittorgarh.com/cloud/report/data-read/98/1/0/2024/0/0/mainboard/0?search=&v=1"]:
    try:
        x = requests.get(cand, headers={**H, "Origin": "https://www.chittorgarh.com", "Referer": "https://www.chittorgarh.com/"}, timeout=30)
        print("TRY", cand, x.status_code, x.text[:400])
    except Exception as e: print("TRY", cand, "ERR", e)
