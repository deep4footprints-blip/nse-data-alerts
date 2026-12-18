import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
js = requests.get("https://www.chittorgarh.com/_next/static/chunks/de42cffa4f929153.js", headers=H, timeout=30).text
i = js.find("cloud/report/data-read/"); print("CTX", js[max(0, i - 1500): i + 900])
for m in re.finditer(r"https?://[a-zA-Z0-9.\-]+\.chittorgarh\.[a-z]+", js): print("HOST", m.group(0))
