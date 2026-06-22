"""Overnight runner — pulls fresh Oura data, updates correlations, saves insight."""
import os
import json
import subprocess
from datetime import date
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path.home() / "Claude" / ".env")

ROOT = Path(__file__).parent
LOG_FILE = ROOT / "data" / "overnight_log.json"


def log_run(status: str, details: dict):
    history = json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else []
    history.append({"date": date.today().isoformat(), "status": status, **details})
    LOG_FILE.write_text(json.dumps(history[-30:], indent=2))


def run():
    print(f"\n{'='*60}")
    print(f"Work Stress Intelligence — Overnight Run {date.today().isoformat()}")
    print(f"{'='*60}\n")

    # Step 1: Pull fresh Oura data
    print("Step 1: Pulling Oura data...")
    try:
        from oura_pull import pull_all
        result = pull_all()
        print(f"  ✓ {result['days'].__len__()} days pulled") if isinstance(result, dict) else None
    except Exception as e:
        print(f"  ✗ Oura pull failed: {e}")
        log_run("failed", {"step": "oura_pull", "error": str(e)})
        return

    # Step 2: Run correlation analysis
    print("\nStep 2: Running correlation analysis...")
    try:
        from correlate import run as run_correlations
        correlations = run_correlations()
        print("  ✓ Correlations updated")
    except Exception as e:
        print(f"  ✗ Correlation failed: {e}")
        log_run("failed", {"step": "correlate", "error": str(e)})
        return

    # Step 3: Generate Claude narrative (if API key present)
    print("\nStep 3: Generating AI insight...")
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("  ⚠ No ANTHROPIC_API_KEY — skipping narrative")
        log_run("partial", {"note": "No Anthropic key — narrative skipped"})
        return

    try:
        import anthropic
        import pandas as pd
        from oura_pull import load as load_oura

        oura_df = pd.DataFrame(load_oura())
        oura_df["stress_ratio"] = oura_df["stress_high_seconds"] / (
            oura_df["stress_high_seconds"] + oura_df["recovery_high_seconds"] + 1
        )

        prompt_file = ROOT / "prompts" / "burnout_narrative.md"
        system_prompt = prompt_file.read_text()
        summary = {
            "avg_readiness": round(float(oura_df["readiness_score"].mean()), 1),
            "avg_sleep_score": round(float(oura_df["sleep_score"].mean()), 1),
            "avg_stress_ratio_pct": round(float(oura_df["stress_ratio"].mean()) * 100, 1),
            "days": len(oura_df),
        }
        user_msg = f"SUMMARY STATS:\n{json.dumps(summary)}\n\nCORRELATIONS:\n{json.dumps(correlations, default=str)}\n\nWrite the 3-paragraph insight narrative."

        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            system=system_prompt,
            messages=[{"role": "user", "content": user_msg}],
        )
        narrative = response.content[0].text
        insight_file = ROOT / "data" / "latest_insight.txt"
        insight_file.write_text(narrative)
        print("  ✓ Insight saved")
        print(f"\n{'-'*50}")
        print(narrative)
        print(f"{'-'*50}")

        log_run("success", {"summary": summary})
    except Exception as e:
        print(f"  ✗ Narrative failed: {e}")
        log_run("failed", {"step": "narrative", "error": str(e)})
        return

    print("\n✓ Overnight run complete.")


if __name__ == "__main__":
    run()
