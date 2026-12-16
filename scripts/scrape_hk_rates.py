import json, os, re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

HK_TZ = timezone(timedelta(hours=8))
TODAY = datetime.now(HK_TZ).strftime("%Y-%m-%d")

# 若原本已有 rates.json 則先讀取作為備份基底
if os.path.exists("rates.json"):
    with open("rates.json", "r", encoding="utf-8") as f:
        data = json.load(f)
else:
    data = {"lastUpdated": TODAY, "hkd": [], "usd": []}

def parse_rate(text):
    m = re.search(r"(\d+\.\d+|\d+)\s*%", text or "")
    return float(m.group(1)) if m else None

def parse_min(text):
    t = (text or "").replace(",", "")
    m = re.search(r"(?:HK\$|US\$|USD|HKD)\s*(\d+)", t)
    return int(m.group(1)) if m else 1

headers = {"User-Agent": "Mozilla/5.0"}

# 1. 抓取 MoneyHero 港元定存表
try:
    r = requests.get("https://www.moneyhero.com.hk/zh/banking/blog/time-deposit/hkd", headers=headers, timeout=20)
    if r.ok:
        soup = BeautifulSoup(r.text, "html.parser")
        new_hkd = []
        for idx, tr in enumerate(soup.select("table tr")):
            cols = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            if len(cols) >= 5 and "%" in (cols[1] + cols[2] + cols[3]):
                bank = cols[0]
                if bank in ("銀行", "Bank"):
                    continue
                is_digital = any(k in bank.lower() for k in ["livi", "mox", "welab", "za", "fusion", "airstar", "大象", "天星", "匯立", "眾安", "富融"])
                note = cols[4]
                new_hkd.append({
                    "id": f"hkd-auto-{idx}",
                    "bank": bank,
                    "type": "DIGITAL" if is_digital else "TRADITIONAL",
                    "r1": None,
                    "r3": parse_rate(cols[1]),
                    "r6": parse_rate(cols[2]),
                    "r12": parse_rate(cols[3]),
                    "min": parse_min(note),
                    "fund": "NEW" if "新資金" in note else "ANY",
                    "note": note[:80]
                })
        if len(new_hkd) >= 5:
            data["hkd"] = new_hkd
except Exception as e:
    print("HKD scrape skipped:", e)

# 2. 抓取 StashAway 美元定存表
try:
    r = requests.get("https://www.stashaway.hk/zh-HK/r/best-usd-time-deposit-interest-rates-and-offers", headers=headers, timeout=20)
    if r.ok:
        soup = BeautifulSoup(r.text, "html.parser")
        new_usd = []
        last_bank = ""
        for idx, tr in enumerate(soup.select("table tr")):
            cols = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            if len(cols) >= 7 and cols[0] != "Bank":
                bank = cols[0] or last_bank
                last_bank = bank
                if not bank:
                    continue
                is_digital = any(k in bank.lower() for k in ["mox", "za", "天星", "富融", "眾安", "匯立", "livi"])
                new_usd.append({
                    "id": f"usd-auto-{idx}",
                    "bank": bank,
                    "type": "DIGITAL" if is_digital else "TRADITIONAL",
                    "r1": parse_rate(cols[2]),
                    "r3": parse_rate(cols[3]),
                    "r6": parse_rate(cols[4]),
                    "r12": parse_rate(cols[5]),
                    "min": parse_min(cols[6]),
                    "fund": "ANY",
                    "note": f"最低存款: {cols[6]}"
                })
        if len(new_usd) >= 5:
            data["usd"] = new_usd
except Exception as e:
    print("USD scrape skipped:", e)

data["lastUpdated"] = TODAY
with open("rates.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("Updated rates.json for", TODAY)
