import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
import urllib3

# Gov websites alli kelavu sala SSL warning barutte, adanna ignore madoke
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Krama website alli iruva mukhya Arecanut varieties
# Bere variety bekandre Krama site alli select madi URL inda VarCode check madi illi add madi
VARIETIES = [
    {"code": "1", "en": "Red", "kn": "Kempu"},
    {"code": "2", "en": "White", "kn": "Bili"},
    {"code": "3", "en": "Rashi", "kn": "Rashi"},
    {"code": "4", "en": "Bette", "kn": "Bette"},
    {"code": "5", "en": "Gorabalu", "kn": "Gorabalu"},
]

def fetch_krama_rates():
    ist = ZoneInfo("Asia/Kolkata")
    now = datetime.now(ist)
    today_str = now.strftime("%d/%m/%Y")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    all_rates = []

    for var in VARIETIES:
        url = (
            f"https://krama.karnataka.gov.in/MainPage/DailyMrktPriceRep2"
            f"?Rep=Com&CommCode=140&VarCode={var['code']}&Date={today_str}"
        )
        try:
            resp = requests.get(url, headers=headers, timeout=20, verify=False)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            tables = soup.find_all("table")
            for table in tables:
                rows = table.find_all("tr")
                for row in rows[1:]:  # Header row skip madodu
                    cols = [c.get_text(strip=True) for c in row.find_all("td")]
                    # Valid market rate row alli kammi andre 5-6 columns irutte
                    if len(cols) >= 5 and any(char.isdigit() for char in cols[-1]):
                        all_rates.append({
                            "market": cols[0],
                            "variety_en": var["en"],
                            "variety_kn": var["kn"],
                            "raw_columns": cols  # First test alli exact column order check madoke
                        })
        except Exception as e:
            print(f"Error fetching VarCode {var['code']}: {e}")

    # Sunday athava holiday iddu ivattina rate illa andre hale data delete agbardu
    if not all_rates and os.path.exists("rates.json"):
        print("No new rates found today. Keeping previous rates.json.")
        return

    output = {
        "date": today_str,
        "last_updated_ist": now.strftime("%d-%m-%Y %I:%M %p"),
        "count": len(all_rates),
        "rates": all_rates
    }

    with open("rates.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(all_rates)} records to rates.json")

if __name__ == "__main__":
    fetch_krama_rates()
