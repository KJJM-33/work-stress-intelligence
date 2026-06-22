"""
Parse a Google Takeout location history export and auto-populate work_log.json.

Usage:
  1. Go to takeout.google.com → select Location History → export
  2. Unzip the export
  3. Run: python parse_google_timeline.py /path/to/Takeout

It scans for the Sedulo office (by name keyword or lat/lng radius), identifies
which days you were there, and merges those into data/work_log.json.
"""
import json
import math
import sys
from datetime import datetime, date
from pathlib import Path

# ── Config — update office address before running ─────────────────────────────
OFFICE_KEYWORDS = ["sedulo", "43 portland street", "portland street"]  # lowercase
OFFICE_LAT = 53.4793       # update with Sedulo Manchester lat if needed
OFFICE_LNG = -2.2408       # update with Sedulo Manchester lng
OFFICE_RADIUS_METRES = 200  # flag as office if within this distance

WORK_LOG_FILE = Path(__file__).parent / "data" / "work_log.json"


def _haversine_metres(lat1, lng1, lat2, lng2) -> float:
    R = 6_371_000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _is_office(name: str, address: str, lat: float, lng: float) -> bool:
    text = (name + " " + address).lower()
    if any(kw in text for kw in OFFICE_KEYWORDS):
        return True
    if lat and lng:
        dist = _haversine_metres(lat, lng, OFFICE_LAT, OFFICE_LNG)
        if dist <= OFFICE_RADIUS_METRES:
            return True
    return False


def _parse_semantic(folder: Path) -> set[str]:
    """Parse Semantic Location History (monthly JSON files — most useful format)."""
    office_days: set[str] = set()
    sem_dir = folder / "Takeout" / "Location History" / "Semantic Location History"
    if not sem_dir.exists():
        # try alternate path
        sem_dir = folder / "Location History" / "Semantic Location History"
    if not sem_dir.exists():
        return office_days

    for json_file in sem_dir.rglob("*.json"):
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
        except Exception:
            continue
        for obj in data.get("timelineObjects", []):
            pv = obj.get("placeVisit")
            if not pv:
                continue
            loc = pv.get("location", {})
            name = loc.get("name", "")
            address = loc.get("address", "")
            lat = loc.get("latitudeE7", 0) / 1e7
            lng = loc.get("longitudeE7", 0) / 1e7
            if not _is_office(name, address, lat, lng):
                continue
            duration = pv.get("duration", {})
            ts = duration.get("startTimestamp") or duration.get("startTimestampMs")
            if ts:
                try:
                    if isinstance(ts, str) and "T" in ts:
                        day = ts[:10]
                    else:
                        day = datetime.fromtimestamp(int(ts) / 1000).strftime("%Y-%m-%d")
                    office_days.add(day)
                except Exception:
                    pass

    print(f"  Semantic history: found {len(office_days)} office days")
    return office_days


def _parse_records(folder: Path) -> set[str]:
    """Parse Records.json (raw GPS points — fallback if no semantic history)."""
    office_days: set[str] = set()
    records_file = next(folder.rglob("Records.json"), None)
    if not records_file:
        return office_days

    print(f"  Parsing Records.json (this may take a moment)...")
    try:
        data = json.loads(records_file.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"  Could not parse Records.json: {e}")
        return office_days

    for loc in data.get("locations", []):
        lat = loc.get("latitudeE7", 0) / 1e7
        lng = loc.get("longitudeE7", 0) / 1e7
        if _haversine_metres(lat, lng, OFFICE_LAT, OFFICE_LNG) > OFFICE_RADIUS_METRES:
            continue
        ts = loc.get("timestamp") or loc.get("timestampMs")
        try:
            if isinstance(ts, str) and "T" in ts:
                day = ts[:10]
            else:
                day = datetime.fromtimestamp(int(ts) / 1000).strftime("%Y-%m-%d")
            office_days.add(day)
        except Exception:
            pass

    print(f"  Records.json: found {len(office_days)} office days")
    return office_days


def load_work_log() -> list[dict]:
    if not WORK_LOG_FILE.exists():
        return []
    return json.loads(WORK_LOG_FILE.read_text())


def save_work_log(entries: list[dict]):
    WORK_LOG_FILE.parent.mkdir(exist_ok=True)
    WORK_LOG_FILE.write_text(json.dumps(sorted(entries, key=lambda x: x["date"]), indent=2))


def merge_office_days(office_days: set[str], dry_run: bool = False) -> dict:
    entries = load_work_log()
    existing_dates = {e["date"] for e in entries}

    added, skipped = [], []
    for day in sorted(office_days):
        d = date.fromisoformat(day)
        if d.weekday() >= 5:
            continue  # skip weekends
        if day in existing_dates:
            skipped.append(day)
            continue
        added.append(day)
        if not dry_run:
            entries.append({
                "date": day,
                "location": "office",
                "lunch": None,
                "lunch_duration_mins": None,
                "commute_mins_each_way": None,
                "meetings": None,
                "self_stress": None,
                "self_energy": None,
                "notes": "auto-imported from Google Timeline",
            })

    wfh_candidates = []
    if entries:
        all_logged = {e["date"] for e in entries}
        from oura_pull import load as load_oura
        oura_dates = {r["day"] for r in load_oura()}
        for day in sorted(oura_dates - all_logged):
            d = date.fromisoformat(day)
            if d.weekday() < 5 and day not in office_days:
                wfh_candidates.append(day)
                if not dry_run:
                    entries.append({
                        "date": day,
                        "location": "wfh",
                        "lunch": None,
                        "lunch_duration_mins": None,
                        "commute_mins_each_way": None,
                        "meetings": None,
                        "self_stress": None,
                        "self_energy": None,
                        "notes": "auto-inferred WFH (not in Google Timeline office visits)",
                    })

    if not dry_run:
        save_work_log(entries)

    return {"office_days_added": added, "skipped_existing": skipped, "wfh_inferred": wfh_candidates}


def run(takeout_folder: str, dry_run: bool = False):
    folder = Path(takeout_folder).expanduser()
    if not folder.exists():
        print(f"Folder not found: {folder}")
        return

    print(f"\nParsing Google Takeout export: {folder}")
    print(f"Office keywords: {OFFICE_KEYWORDS}")
    print(f"Office coords: {OFFICE_LAT}, {OFFICE_LNG} (±{OFFICE_RADIUS_METRES}m)\n")

    office_days = _parse_semantic(folder)
    if not office_days:
        office_days = _parse_records(folder)

    if not office_days:
        print("\nNo office visits found. Check OFFICE_KEYWORDS / coords at top of file.")
        return

    print(f"\nOffice days detected: {sorted(office_days)}\n")
    result = merge_office_days(office_days, dry_run=dry_run)

    print(f"Office days added to work log: {len(result['office_days_added'])}")
    print(f"WFH days inferred:             {len(result['wfh_inferred'])}")
    print(f"Skipped (already logged):      {len(result['skipped_existing'])}")
    if dry_run:
        print("\n[DRY RUN — nothing written. Remove --dry-run to apply.]")
    else:
        print(f"\nwork_log.json updated → {WORK_LOG_FILE}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python parse_google_timeline.py /path/to/Takeout [--dry-run]")
        print("\nBefore running, update OFFICE_KEYWORDS and OFFICE_LAT/LNG at the top of this file.")
        sys.exit(1)

    dry = "--dry-run" in sys.argv
    run(sys.argv[1], dry_run=dry)
