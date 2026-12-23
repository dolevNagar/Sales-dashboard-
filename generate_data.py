"""מייצר נתוני דמו סינתטיים לדשבורד רומינג וקשרי מפעילים.
הנתונים מומצאים לצורך הדגמה בלבד — אינם נתוני חברה אמיתית."""
import json, random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
OPERATORS = ["מפעיל A (אירופה)", "מפעיל B (ארה\"ב)", "מפעיל C (אסיה)", "מפעיל D (אירופה)", "מפעיל E (מזה\"ת)"]
COUNTRIES = ["גרמניה", "ארה\"ב", "תאילנד", "צרפת", "איטליה", "ספרד", "בריטניה", "יפן"]
today = date.today()
daily = []
for i in range(180, -1, -1):
    d = today - timedelta(days=i)
    season = 1 + 0.45 * max(0, (d.month in (7, 8, 12))) + (0.25 if d.weekday() in (4, 5) else 0)
    for op in OPERATORS:
        base = random.uniform(0.7, 1.3)
        gb = round(random.gauss(420, 60) * season * base, 1)
        daily.append({
            "date": d.isoformat(), "operator": op,
            "country": random.choice(COUNTRIES),
            "data_gb": gb, "minutes": int(gb * random.uniform(18, 26)),
            "revenue_ils": round(gb * random.uniform(11, 15), 0),
            "cost_ils": round(gb * random.uniform(7, 10), 0),
            "package_utilization_pct": round(min(99, random.gauss(78, 12)), 1),
        })
# חריגות מכוונות לבקרת נתונים
for row in random.sample(daily, 6):
    row["data_gb"] = round(row["data_gb"] * random.uniform(2.6, 3.4), 1)
    row["anomaly"] = True
settlements = []
for m in range(6):
    month = (today.replace(day=1) - timedelta(days=30 * m)).strftime("%Y-%m")
    for op in OPERATORS:
        invoiced = round(random.uniform(180_000, 420_000))
        expected = round(invoiced * random.uniform(0.97, 1.03))
        settlements.append({"month": month, "operator": op, "invoiced_ils": invoiced,
                            "expected_ils": expected, "diff_ils": invoiced - expected,
                            "status": "אושר" if abs(invoiced - expected) < 4000 else "בבדיקה"})
Path("data.json").write_text(json.dumps(
    {"generated_at": today.isoformat(), "demo": True, "daily": daily, "settlements": settlements},
    ensure_ascii=False), encoding="utf-8")
print(f"daily={len(daily)} settlements={len(settlements)}")
