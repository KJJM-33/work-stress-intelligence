"""Correlation analysis: Oura metrics vs work conditions and accounting calendar."""
import json
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from oura_pull import load as load_oura
from accounting_calendar import get_stress_windows

WORK_LOG_FILE = Path(__file__).parent / "data" / "work_log.json"
RESULTS_FILE = Path(__file__).parent / "data" / "correlations.json"


def load_work_log() -> pd.DataFrame:
    if not WORK_LOG_FILE.exists():
        return pd.DataFrame()
    data = json.loads(WORK_LOG_FILE.read_text())
    if not data:
        return pd.DataFrame()
    return pd.DataFrame(data).set_index("date")


def build_master_df() -> pd.DataFrame:
    oura = pd.DataFrame(load_oura())
    oura["date"] = pd.to_datetime(oura["day"])
    oura = oura.set_index("day")
    oura["stress_ratio"] = oura["stress_high_seconds"] / (
        oura["stress_high_seconds"] + oura["recovery_high_seconds"] + 1
    )
    oura["dow"] = pd.to_datetime(oura.index).day_name()
    oura["is_weekday"] = pd.to_datetime(oura.index).weekday < 5

    work = load_work_log()
    if not work.empty:
        oura = oura.join(work[["location", "lunch", "lunch_duration_mins", "meetings", "self_stress", "self_energy"]], how="left")

    windows = get_stress_windows(n_days_before=7)
    oura["in_stress_window"] = False
    oura["stress_window_label"] = None
    for w in windows:
        mask = (oura.index >= w["window_start"]) & (oura.index <= w["window_end"])
        oura.loc[mask, "in_stress_window"] = True
        oura.loc[mask, "stress_window_label"] = w["label"]

    return oura


def work_condition_comparison(df: pd.DataFrame) -> dict:
    """Compare key Oura metrics across work conditions."""
    results = {}
    metrics = ["readiness_score", "stress_ratio", "sleep_score", "hrv_balance"]

    if "location" not in df.columns:
        return {"error": "No work log data yet — log at least a few days first"}

    loc_df = df[df["location"].notna()]
    if not loc_df.empty:
        results["wfh_vs_office"] = {}
        for m in metrics:
            if m in loc_df.columns:
                grouped = loc_df.groupby("location")[m].agg(["mean", "count"]).round(1).to_dict()
                results["wfh_vs_office"][m] = grouped

    lunch_df = df[df["lunch"].notna()]
    if not lunch_df.empty:
        results["lunch_vs_no_lunch"] = {}
        for m in metrics:
            if m in lunch_df.columns:
                grouped = lunch_df.groupby("lunch")[m].agg(["mean", "count"]).round(1).to_dict()
                results["lunch_vs_no_lunch"][m] = grouped

    return results


def calendar_impact(df: pd.DataFrame) -> dict:
    """Compare metrics in vs out of accounting stress windows."""
    metrics = ["readiness_score", "stress_ratio", "sleep_score", "hrv_balance"]
    results = {}
    for m in metrics:
        if m not in df.columns:
            continue
        in_window = df[df["in_stress_window"] == True][m].mean()
        out_window = df[df["in_stress_window"] == False][m].mean()
        results[m] = {
            "in_stress_window_avg": round(float(in_window), 1) if pd.notna(in_window) else None,
            "baseline_avg": round(float(out_window), 1) if pd.notna(out_window) else None,
            "delta": round(float(in_window - out_window), 1) if pd.notna(in_window) and pd.notna(out_window) else None,
        }
    return results


def dow_patterns(df: pd.DataFrame) -> dict:
    """Average readiness and stress by day of week (weekdays only)."""
    weekday_df = df[df["is_weekday"]]
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    metrics = ["readiness_score", "stress_ratio", "sleep_score"]
    results = {}
    for m in metrics:
        if m in weekday_df.columns:
            by_dow = weekday_df.groupby("dow")[m].mean().reindex(order).round(1)
            results[m] = by_dow.dropna().to_dict()
    return results


def run() -> dict:
    df = build_master_df()
    results = {
        "generated": date.today().isoformat(),
        "days_analysed": len(df),
        "work_condition_comparison": work_condition_comparison(df),
        "calendar_impact": calendar_impact(df),
        "dow_patterns": dow_patterns(df),
    }
    RESULTS_FILE.parent.mkdir(exist_ok=True)
    RESULTS_FILE.write_text(json.dumps(results, indent=2, default=str))
    print(f"Correlations saved → {RESULTS_FILE}")
    return results


if __name__ == "__main__":
    import pprint
    pprint.pprint(run())
