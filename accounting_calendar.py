"""Sedulo accounting calendar — month-end, tax deadlines, board packs."""
from datetime import date

EVENTS: list[dict] = [
    # Month-end close windows (Sedulo runs close by ~5th of following month)
    {"date": "2026-03-31", "type": "month_end", "label": "March month-end close"},
    {"date": "2026-04-01", "type": "close_window", "label": "April close crunch begins"},
    {"date": "2026-04-05", "type": "close_window", "label": "April close crunch ends"},
    {"date": "2026-04-30", "type": "month_end", "label": "April month-end close"},
    {"date": "2026-05-01", "type": "close_window", "label": "May close crunch begins"},
    {"date": "2026-05-05", "type": "close_window", "label": "May close crunch ends"},
    {"date": "2026-05-31", "type": "month_end", "label": "May month-end close"},
    {"date": "2026-06-01", "type": "close_window", "label": "June close crunch begins"},
    {"date": "2026-06-05", "type": "close_window", "label": "June close crunch ends"},
    {"date": "2026-06-30", "type": "month_end", "label": "June month-end close"},
    {"date": "2026-07-01", "type": "close_window", "label": "July close crunch begins"},
    {"date": "2026-07-05", "type": "close_window", "label": "July close crunch ends"},

    # UK VAT quarters (common for Sedulo clients)
    {"date": "2026-05-07", "type": "vat_deadline", "label": "VAT Q1 (Jan-Mar) due"},
    {"date": "2026-08-07", "type": "vat_deadline", "label": "VAT Q2 (Apr-Jun) due"},

    # Board packs (estimated — typically 2 weeks after close)
    {"date": "2026-04-15", "type": "board_pack", "label": "Board pack: Q1 financials"},
    {"date": "2026-07-15", "type": "board_pack", "label": "Board pack: Q2 financials"},
]


def get_events_for_range(start: str, end: str) -> list[dict]:
    s, e = date.fromisoformat(start), date.fromisoformat(end)
    return [ev for ev in EVENTS if s <= date.fromisoformat(ev["date"]) <= e]


def get_stress_windows(n_days_before: int = 7) -> list[dict]:
    """Return date ranges considered high-stress (n days before each key event)."""
    from datetime import timedelta
    windows = []
    for ev in EVENTS:
        if ev["type"] in ("month_end", "vat_deadline", "board_pack"):
            ev_date = date.fromisoformat(ev["date"])
            windows.append({
                "label": ev["label"],
                "type": ev["type"],
                "window_start": (ev_date - timedelta(days=n_days_before)).isoformat(),
                "window_end": ev["date"],
            })
    return windows


if __name__ == "__main__":
    for e in EVENTS:
        print(f"{e['date']}  {e['type']:15s}  {e['label']}")
