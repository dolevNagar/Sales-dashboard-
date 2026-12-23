"""מושך מחירי מניות תקשורת ישראליות מ-Yahoo Finance לתוך telecom.json.
סלקום (CEL.TA), פרטנר (PTNR.TA), בזק — החברה האם של פלאפון (BEZQ.TA).
הוט מובייל פרטית ואינה נסחרת."""
import json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}
TICKERS = {"cellcom": "CEL.TA", "partner": "PTNR.TA", "bezeq": "BEZQ.TA"}


def fetch(symbol):
    q = urllib.parse.quote(symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{q}?range=3y&interval=1d"
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.load(resp)["chart"]["result"][0]
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))
    stamps, closes = result["timestamp"], result["indicators"]["quote"][0]["close"]
    return [{"date": datetime.fromtimestamp(t, timezone.utc).date().isoformat(),
             "value": round(c / 100, 2)}  # אגורות -> שקלים
            for t, c in zip(stamps, closes) if c is not None]


def main():
    data = {"updated_at": datetime.now(timezone.utc).isoformat(),
            "source": "Yahoo Finance (TASE)", "series": {k: fetch(v) for k, v in TICKERS.items()}}
    Path("telecom.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for k, v in data["series"].items():
        print(k, len(v), v[-1])


if __name__ == "__main__":
    main()
