import requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
for y in (2024,):
    r = requests.get(f"https://www.chittorgarh.com/report/ipo-subscription-listing-details/98/mainboard/all/?year={y}", headers=H, timeout=40)
    open(f"research/probe_{y}.html", "w").write(r.text)
    print(y, len(r.text), "Unimech" in r.text, "Bajaj Housing" in r.text)
