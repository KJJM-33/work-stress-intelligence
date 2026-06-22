"""Pull 90 days of Oura data: readiness, stress, sleep, activity."""
import os
import json
import requests
from datetime import date, timedelta
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path.home() / "Claude" / ".env")

TOKEN = os.getenv("OURA_ACCESS_TOKEN")
BASE = "https://api.ouraring.com/v2/usercollection"
DATA_FILE = Path(__file__).parent / "data" / "oura_90d.json"

DAYS_BACK = 90


def _headers():
    return {"Authorization": f"Bearer {TOKEN}"}


def _date_range():
    end = date.today()
    start = end - timedelta(days=DAYS_BACK)
    return start.isoformat(), end.isoformat()


def _fetch(endpoint: str, start: str, end: str) -> list[dict]:
    url = f"{BASE}/{endpoint}"
    params = {"start_date": start, "end_date": end}
    r = requests.get(url, headers=_headers(), params=params, timeout=30)
    r.raise_for_status()
    return r.json().get("data", [])


def pull_all() -> dict:
    start, end = _date_range()
    print(f"Pulling Oura data {start} → {end}")

    readiness = _fetch("daily_readiness", start, end)
    stress = _fetch("daily_stress", start, end)
    sleep = _fetch("daily_sleep", start, end)
    activity = _fetch("daily_activity", start, end)

    readiness_map = {r["day"]: r for r in readiness}
    stress_map = {s["day"]: s for s in stress}
    sleep_map = {sl["day"]: sl for sl in sleep}
    activity_map = {a["day"]: a for a in activity}

    all_days = sorted(set(readiness_map) | set(stress_map) | set(sleep_map))
    merged = []
    for day in all_days:
        r = readiness_map.get(day, {})
        s = stress_map.get(day, {})
        sl = sleep_map.get(day, {})
        ac = activity_map.get(day, {})
        contrib = r.get("contributors", {})
        merged.append({
            "day": day,
            "readiness_score": r.get("score"),
            "hrv_balance": contrib.get("hrv_balance"),
            "resting_heart_rate_score": contrib.get("resting_heart_rate"),
            "recovery_index": contrib.get("recovery_index"),
            "sleep_balance": contrib.get("sleep_balance"),
            "activity_balance": contrib.get("activity_balance"),
            "body_temp_deviation": r.get("temperature_deviation"),
            "stress_high_seconds": s.get("stress_high"),
            "recovery_high_seconds": s.get("recovery_high"),
            "day_summary": s.get("day_summary"),
            "sleep_score": sl.get("score"),
            "sleep_deep": sl.get("contributors", {}).get("deep_sleep"),
            "sleep_efficiency": sl.get("contributors", {}).get("efficiency"),
            "sleep_rem": sl.get("contributors", {}).get("rem_sleep"),
            "active_calories": ac.get("active_calories"),
            "steps": ac.get("steps"),
        })

    print(f"  {len(merged)} days pulled")
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(json.dumps(merged, indent=2))
    print(f"  Saved → {DATA_FILE}")
    return {"days": merged, "pulled_at": date.today().isoformat(), "start": start, "end": end}


def load() -> list[dict]:
    if not DATA_FILE.exists():
        print("No data file found — running pull_all()")
        pull_all()
    return json.loads(DATA_FILE.read_text())


if __name__ == "__main__":
    pull_all()
