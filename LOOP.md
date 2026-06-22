# LOOP — Work Stress Intelligence

## Goal
Build a personal Streamlit dashboard that correlates Oura readiness/HRV data with the Sedulo accounting calendar, confirms the burnout pattern is real, and produces a shareable case study.

## Loop Instruction
Each iteration: check what data and analysis exists → build the next piece → validate that the output looks meaningful with real data → mark done → continue.

---

## Phases

### Phase 1 — Oura API connection [x]
- Token confirmed working (OURA_ACCESS_TOKEN in ~/Claude/.env)
- `oura_pull.py` built — fetches readiness, stress, sleep, activity
- 91 days pulled to `data/oura_90d.json`

### Phase 2 — Accounting calendar [x]
- `accounting_calendar.py` built (renamed from calendar.py — stdlib clash)
- Covers month-end close, VAT deadlines, board packs through Aug 2026

### Phase 3 — Correlation analysis [x]
- `correlate.py` built — work condition comparison + calendar impact + DOW patterns
- Early finding: stress ratio spikes 50% in accounting deadline windows (0.4 → 0.6)
- Wednesday/Thursday worst days; Monday best

### Phase 4 — Claude narrative [x]
- `prompts/burnout_narrative.md` written — 3-paragraph finance coach style
- Wired into `dashboard.py` Tab 5 and `overnight.py`

### Phase 5 — Streamlit dashboard [x]
- `dashboard.py` live on port 8504 — 5 tabs: Overview, Work Conditions, Calendar Impact, Log Today, AI Insight
- `overnight.py` registered with launchd (23:30 nightly) — auto-pulls Oura + re-runs correlations + generates narrative

### Phase 5b — Work conditions experiment [x]
- `work_log.py` CLI built for daily logging
- `parse_google_timeline.py` built — auto-labels office/WFH days from Google Takeout export
- `experiment.md` — 8-week M-F protocol written (starts 2026-06-23)
- GitHub repo live: https://github.com/KJJM-33/work-stress-intelligence

### Phase 6 — Case study [ ]
- Write a 300-word LinkedIn post: "I ran an 8-week biometric experiment on my own stress"
- Screenshot dashboard as the visual
- **Done when:** post drafted and saved to `case_study_draft.md`
- **Earliest viable:** 2026-08-15 (end of 8-week experiment)

---

## Current Phase
> Experiment running (2026-06-23 → 2026-08-15). Daily action: log work conditions via `python work_log.py log` or dashboard Tab 4.
> Google Maps Timeline enabled — export via takeout.google.com after 30 days, then run `parse_google_timeline.py` to auto-backfill.

## Done Condition
8-week experiment complete. Work condition comparison populated. Case study drafted. Pattern validated or disproved with real data.
