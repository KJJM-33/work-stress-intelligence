# work-stress-intelligence — Work Stress Intelligence for Finance Teams

SaaS for finance directors and controllers: correlate Oura/Whoop wearable data with the accounting calendar to surface team burnout risk before it hits.

## What It Does

Imports wearable data (readiness, HRV, sleep score) and maps it against the accounting calendar (month-end close dates, tax deadlines, audit windows, board pack due dates). Surfaces patterns: who is running below baseline during which calendar events, predicts high-risk windows, suggests pre-emptive adjustments (resource cover, deadline flexibility).

## Audience

- Finance directors / controllers at SMEs and mid-market firms
- HR business partners in finance functions
- Finance managers who want to self-monitor their own burnout risk

## Why It's Interesting

Finance teams have predictable, recurring stress events (month-end, year-end, audit) that are invisible to standard HR tools. Wearable data is already being collected by the people who can afford this tool. The correlation hasn't been productised for this vertical.

## Commercial Model

- Phase 1: Free personal tool (Keyaan's own data) → validates the concept and creates demo content
- Phase 2: B2B SaaS — £49/month per user, sold to finance directors
- Data sources: Oura API (primary), Whoop API (secondary)

## Stack

- Python (Oura API, data processing, pandas)
- Accounting calendar: manually defined or imported from Xero (close dates)
- Claude API (pattern interpretation, narrative insights)
- Streamlit (dashboard)
- Optional: Slack alert when a team member's readiness drops below threshold during a high-risk window

## Phase 1 — Personal Validation

Use Keyaan's own Oura data. Map against Sedulo's actual month-end close calendar. Build a simple correlation analysis: does readiness/HRV drop in the 5 days before and during month-end? Export as a case study.

## Files

```
work-stress-intelligence/
├── CLAUDE.md           ← this file
├── LOOP.md             ← loop engineering goal doc
├── oura_pull.py        ← Oura API data fetcher
├── calendar.py         ← accounting calendar definition
├── correlate.py        ← readiness vs calendar event analysis
├── dashboard.py        ← Streamlit dashboard
├── prompts/
│   └── burnout_narrative.md  ← Claude prompt: pattern data → insight text
└── data/
    └── .gitkeep        ← never commit personal health data
```

## Done When

- Oura data pulling and stored locally (not committed)
- Accounting calendar defined with Sedulo dates
- Correlation analysis run and chart produced
- Streamlit dashboard showing readiness timeline vs close calendar
- Claude narrative: "Your worst readiness scores correlate with month-end + audit overlap"
