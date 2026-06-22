# Work Stress Experiment — Monday to Friday Protocol

**Subject:** Keyaan Martin, CIMA part-qualified, Sedulo (London)  
**Wearable:** Oura Ring (readiness, HRV, sleep, physiological stress)  
**Duration:** 8 weeks (40 working days)  
**Start date:** 2026-06-23

---

## Research Questions

1. Does working from the office measurably increase physiological stress vs WFH?
2. Does skipping lunch show up in next-day Oura readiness?
3. Which day of the week produces the highest stress load?
4. Do Oura stress levels spike in the 7 days before month-end close at Sedulo?

---

## Variables Tracked

| Variable | How measured | Source |
|----------|-------------|--------|
| Physiological stress (mins) | `stress_high_seconds` | Oura API (auto) |
| Readiness score | `readiness_score` | Oura API (auto) |
| HRV balance | `hrv_balance` | Oura API (auto) |
| Sleep score | `sleep_score` | Oura API (auto) |
| Work location | WFH / Office | Work log (manual, 30 sec) |
| Lunch taken | Yes / No + duration | Work log (manual) |
| Meeting count | Integer | Work log (manual) |
| Self-reported stress | 1-10 | Work log (manual) |
| Self-reported energy | 1-10 | Work log (manual) |

---

## Week-by-Week Protocol

### Weeks 1–2 (23 Jun – 4 Jul): Baseline — Natural pattern
**No behaviour changes.** Log work conditions as they naturally occur.  
Aim: capture your real baseline before any controlled conditions.

### Weeks 3–4 (7 Jul – 18 Jul): Office heavy
**Try to be in the office Mon–Thu.** Friday WFH (standard).  
Control: lunch as you normally would — don't force it.  
Aim: isolate the office variable.

### Weeks 5–6 (21 Jul – 1 Aug): WFH heavy
**Try to be WFH Mon–Wed.** Office Thu–Fri.  
Control: same lunch behaviour as previous block.  
Aim: direct WFH vs office comparison.

### Weeks 7–8 (4 Aug – 15 Aug): Lunch experiment
**Back to your natural location mix.**  
Week 7: Take a proper lunch (≥30 min, away from desk) every day.  
Week 8: Skip lunch or eat at desk (as you normally would on busy days).  
Aim: cleanest isolation of the lunch variable.

---

## Daily Routine

| Time | Action |
|------|--------|
| Morning (Oura auto) | Ring syncs overnight data automatically |
| Evening (~6pm) | Log today: `python work_log.py log` (60 seconds) or use dashboard Tab 4 |
| Overnight (auto) | `overnight.py` runs — pulls Oura, updates correlations, generates insight |

---

## Controlled Variables (keep constant across all weeks)

- Sleep target: 7.5–8 hours (same bedtime window where possible)
- Alcohol: note in the work log if you drink — it will confound HRV badly
- Exercise: note any training days — Oura factors this in but useful context
- Caffeine: keep consistent (or log deviations)

---

## What "Success" Looks Like

After 8 weeks you'll have:
- **40 data points** with matched Oura + work condition labels
- Statistical comparison: office vs WFH (readiness delta, stress delta)
- Statistical comparison: lunch vs no lunch (next-day readiness delta)
- Day-of-week heatmap (which days destroy you)
- Month-end close correlation (does body anticipate it?)
- A Claude narrative interpretation of all of it
- A LinkedIn post with real data: "I ran an 8-week biometric experiment on my own stress"

---

## Confounders to Watch For

- Month-end close at Sedulo falls during Weeks 3 and 7 — flag those days
- If you get ill, exclude those days from analysis (mark `notes: sick` in log)
- Bank holidays / working from client sites — log as-is with a note
- Don't let the experiment change your behaviour outside the controlled variable

---

## Log Command Reference

```bash
# Log today's conditions (interactive CLI)
cd ~/Claude/work-stress-intelligence
python work_log.py log

# View last 14 days of logs
python work_log.py view

# Log a past date (YYYY-MM-DD)
python work_log.py log 2026-06-20

# Run overnight analysis manually
python overnight.py

# Pull fresh Oura data
python oura_pull.py

# Run correlations
python correlate.py

# Launch dashboard
streamlit run dashboard.py
```

---

## Hypothesis (pre-experiment)

Office days will show ~5–8% lower readiness and ~20% higher physiological stress hours than WFH days.  
Skipped lunch days will show a statistically visible drop in next-day readiness (~3–5 points).  
The 5 days before month-end will be the single highest-stress window of the month.
