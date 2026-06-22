# LOOP — Work Stress Intelligence

## Goal
Build a personal Streamlit dashboard that correlates Oura readiness/HRV data with the Sedulo accounting calendar, confirms the burnout pattern is real, and produces a shareable case study.

## Loop Instruction
Each iteration: check what data and analysis exists → build the next piece → validate that the output looks meaningful with real data → mark done → continue.

---

## Phases

### Phase 1 — Oura API connection [ ]
- Get Oura personal access token from https://cloud.ouraring.com/personal-access-tokens
- Build `oura_pull.py`: fetch last 90 days of daily readiness, HRV, and sleep scores
- Save to `data/oura_90d.json` (local only, never commit)
- **Done when:** 90 days of data in the file

### Phase 2 — Accounting calendar [ ]
- Build `calendar.py`: define Sedulo's month-end close dates, tax deadlines, and any audit windows for the last 90 days as a list of `{ date, event_type, label }` dicts
- **Done when:** calendar covers the same 90-day window as Oura data

### Phase 3 — Correlation analysis [ ]
- Build `correlate.py`: for each calendar event, calculate average readiness in the 7 days before, during, and after
- Output: DataFrame with `event`, `pre_avg`, `during_avg`, `post_avg`, `delta`
- Chart: readiness timeline with calendar events overlaid as vertical markers
- **Done when:** chart clearly shows (or disproves) the pattern

### Phase 4 — Claude narrative [ ]
- Write `prompts/burnout_narrative.md` — receives correlation results + event list, outputs a 3-paragraph plain-English insight: what the data shows, which event types hit hardest, what to do differently
- **Done when:** Claude output reads like a health/performance coach, not a data dump

### Phase 5 — Streamlit dashboard [ ]
- Build `dashboard.py` with:
  - Tab 1: Readiness timeline + calendar overlay (chart from Phase 3)
  - Tab 2: Event-by-event table (pre/during/post averages)
  - Tab 3: Claude insight narrative
- **Done when:** dashboard runs locally and looks clean enough to screenshot for LinkedIn/content

### Phase 6 — Case study [ ]
- Write a 300-word LinkedIn post: "I mapped my Oura data against month-end close — here's what I found"
- Screenshot dashboard as the visual
- **Done when:** post drafted and saved to `case_study_draft.md`

---

## Current Phase
> Phase 1 — need Oura personal access token

## Done Condition
All 6 phases checked. Dashboard live locally. Case study drafted. Pattern validated or disproved with real data.
