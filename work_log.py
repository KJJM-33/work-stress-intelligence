"""CLI to log and view daily work conditions for the stress experiment."""
import json
import sys
from datetime import date
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm

LOG_FILE = Path(__file__).parent / "data" / "work_log.json"
console = Console()


def load_log() -> list[dict]:
    if not LOG_FILE.exists():
        return []
    return json.loads(LOG_FILE.read_text())


def save_log(entries: list[dict]):
    LOG_FILE.parent.mkdir(exist_ok=True)
    LOG_FILE.write_text(json.dumps(sorted(entries, key=lambda x: x["date"]), indent=2))


def log_today(target_date: str | None = None):
    entries = load_log()
    today = target_date or date.today().isoformat()
    existing = next((e for e in entries if e["date"] == today), None)
    if existing:
        overwrite = Confirm.ask(f"Entry for {today} exists. Overwrite?")
        if not overwrite:
            return
        entries = [e for e in entries if e["date"] != today]

    console.print(f"\n[bold cyan]Work Log — {today}[/bold cyan]\n")

    location = Prompt.ask("Work location", choices=["wfh", "office"], default="office")
    lunch = Confirm.ask("Did you take a proper lunch break (≥30 min away from desk)?")
    lunch_duration = None
    if lunch:
        lunch_duration = int(Prompt.ask("Lunch duration (minutes)", choices=["15", "30", "45", "60"], default="30"))

    commute_mins = None
    if location == "office":
        commute_mins = int(Prompt.ask("Commute time each way (minutes)", default="45"))

    meetings = int(Prompt.ask("Number of meetings / calls today", default="3"))
    self_stress = int(Prompt.ask("Self-reported stress (1=calm, 10=very stressed)", default="5"))
    energy = int(Prompt.ask("Self-reported energy (1=drained, 10=high)", default="5"))
    notes = Prompt.ask("Notes (optional — leave blank to skip)", default="")

    entry = {
        "date": today,
        "location": location,
        "lunch": lunch,
        "lunch_duration_mins": lunch_duration,
        "commute_mins_each_way": commute_mins,
        "meetings": meetings,
        "self_stress": self_stress,
        "self_energy": energy,
        "notes": notes or None,
    }
    entries.append(entry)
    save_log(entries)
    console.print(f"\n[green]Logged {today}[/green]")


def view_log(n: int = 14):
    entries = load_log()
    if not entries:
        console.print("[yellow]No entries yet. Run: python work_log.py log[/yellow]")
        return

    recent = sorted(entries, key=lambda x: x["date"], reverse=True)[:n]
    t = Table(title=f"Work Log (last {n} days)", show_lines=True)
    t.add_column("Date", style="cyan")
    t.add_column("Location")
    t.add_column("Lunch")
    t.add_column("Commute")
    t.add_column("Meetings")
    t.add_column("Self Stress")
    t.add_column("Self Energy")
    t.add_column("Notes")

    for e in recent:
        lunch_str = f"{'Yes' if e['lunch'] else 'No'} ({e['lunch_duration_mins']}m)" if e["lunch"] else "No"
        t.add_row(
            e["date"],
            e["location"].upper(),
            lunch_str,
            f"{e['commute_mins_each_way']}m" if e["commute_mins_each_way"] else "—",
            str(e["meetings"]),
            f"{e['self_stress']}/10",
            f"{e['self_energy']}/10",
            e["notes"] or "—",
        )

    console.print(t)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "log"
    target = sys.argv[2] if len(sys.argv) > 2 else None

    if cmd == "log":
        log_today(target)
    elif cmd == "view":
        view_log(int(target) if target else 14)
    else:
        console.print("[red]Usage: python work_log.py [log|view] [date|n][/red]")
