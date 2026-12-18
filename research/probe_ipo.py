import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
t = open("research/probe_2024.html").read()
src = re.findall(r'<script[^>]+src="([^"]+)"', t)
hits = []
for s in src:
    try: js = requests.get("https://www.chittorgarh.com" + s, headers=H, timeout=30).text
    except Exception as e: print("err", s, e); continue
    for m in re.finditer(r"(https?://[a-zA-Z0-9.\-]+(?:/[a-zA-Z0-9_\-./]*)?(?:data-read|report|cloud)[^\"'`\s]{0,120})", js): hits.append((s, m.group(1)))
    for m in re.finditer(r"[\"'`]([^\"'`]{0,80}data-read[^\"'`]{0,160})[\"'`]", js): hits.append((s, m.group(1)))
for h in sorted(set(hits))[:40]: print("HIT", h)
print("done", len(src))
