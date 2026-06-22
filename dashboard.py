"""Streamlit dashboard — Work Stress Intelligence."""
import json
import os
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
load_dotenv(Path.home() / "Claude" / ".env")

st.set_page_config(page_title="Work Stress Intelligence", page_icon="🧠", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
OURA_FILE = DATA_DIR / "oura_90d.json"
WORK_LOG_FILE = DATA_DIR / "work_log.json"
CORRELATIONS_FILE = DATA_DIR / "correlations.json"


@st.cache_data(ttl=3600)
def load_oura_df() -> pd.DataFrame:
    if not OURA_FILE.exists():
        return pd.DataFrame()
    data = json.loads(OURA_FILE.read_text())
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["day"])
    df["stress_ratio"] = df["stress_high_seconds"] / (df["stress_high_seconds"] + df["recovery_high_seconds"] + 1)
    df["stress_hours"] = df["stress_high_seconds"] / 3600
    df["recovery_hours"] = df["recovery_high_seconds"] / 3600
    return df.sort_values("date")


@st.cache_data(ttl=300)
def load_work_log_df() -> pd.DataFrame:
    if not WORK_LOG_FILE.exists():
        return pd.DataFrame()
    data = json.loads(WORK_LOG_FILE.read_text())
    if not data:
        return pd.DataFrame()
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    return df


def load_correlations() -> dict:
    if not CORRELATIONS_FILE.exists():
        return {}
    return json.loads(CORRELATIONS_FILE.read_text())


def generate_narrative(oura_df: pd.DataFrame, correlations: dict) -> str:
    import anthropic
    prompt_file = Path(__file__).parent / "prompts" / "burnout_narrative.md"
    system_prompt = prompt_file.read_text()

    summary = {
        "avg_readiness": round(oura_df["readiness_score"].mean(), 1),
        "avg_sleep_score": round(oura_df["sleep_score"].mean(), 1),
        "avg_stress_ratio_pct": round(oura_df["stress_ratio"].mean() * 100, 1),
        "avg_hrv_balance": round(oura_df["hrv_balance"].mean(), 1) if "hrv_balance" in oura_df else None,
        "days": len(oura_df),
    }

    user_msg = f"""Here is the biometric and work conditions analysis:

SUMMARY STATS:
{json.dumps(summary, indent=2)}

CORRELATION RESULTS:
{json.dumps(correlations, indent=2, default=str)}

Write the 3-paragraph insight narrative."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=system_prompt,
        messages=[{"role": "user", "content": user_msg}],
    )
    return response.content[0].text


# ── Sidebar ──────────────────────────────────────────────────────────────────
st.sidebar.title("🧠 Work Stress Intelligence")
st.sidebar.caption("Personal Oura + work conditions analysis")

if st.sidebar.button("🔄 Refresh Oura Data"):
    import subprocess
    subprocess.run(["python", str(Path(__file__).parent / "oura_pull.py")], check=False)
    st.cache_data.clear()
    st.rerun()

if st.sidebar.button("📊 Re-run Correlations"):
    import subprocess
    subprocess.run(["python", str(Path(__file__).parent / "correlate.py")], check=False)
    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()
st.sidebar.caption(f"Data as of: {date.today().isoformat()}")

# ── Load data ─────────────────────────────────────────────────────────────────
oura_df = load_oura_df()
work_df = load_work_log_df()
correlations = load_correlations()

if oura_df.empty:
    st.error("No Oura data yet. Run: `python oura_pull.py`")
    st.stop()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview", "🏠 Work Conditions", "📅 Calendar Impact", "📝 Log Today", "🤖 AI Insight"
])


# ── Tab 1: Overview ───────────────────────────────────────────────────────────
with tab1:
    st.header("Readiness & Stress — Last 90 Days")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Readiness", f"{oura_df['readiness_score'].mean():.0f}/100")
    c2.metric("Avg Sleep Score", f"{oura_df['sleep_score'].mean():.0f}/100")
    c3.metric("Avg Stress Ratio", f"{oura_df['stress_ratio'].mean()*100:.0f}%")
    c4.metric("Days Tracked", len(oura_df))

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=oura_df["date"], y=oura_df["readiness_score"],
                             name="Readiness", line=dict(color="#2196F3", width=2)))
    fig.add_trace(go.Scatter(x=oura_df["date"], y=oura_df["sleep_score"],
                             name="Sleep Score", line=dict(color="#9C27B0", width=2)))
    fig.add_trace(go.Bar(x=oura_df["date"], y=oura_df["stress_hours"],
                         name="Stress Hours", marker_color="rgba(244,67,54,0.4)", yaxis="y2"))

    fig.update_layout(
        yaxis=dict(title="Score (0-100)", range=[0, 105]),
        yaxis2=dict(title="Stress (hours)", overlaying="y", side="right", showgrid=False),
        legend=dict(orientation="h", y=1.1),
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Day-of-week patterns")
        dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        dow_df = oura_df.copy()
        dow_df["dow"] = dow_df["date"].dt.day_name()
        dow_df = dow_df[dow_df["dow"].isin(dow_order)]
        avg_by_dow = dow_df.groupby("dow")[["readiness_score", "stress_ratio"]].mean().reindex(dow_order)
        avg_by_dow["stress_ratio_pct"] = avg_by_dow["stress_ratio"] * 100
        fig2 = px.bar(avg_by_dow, y=["readiness_score", "stress_ratio_pct"],
                      barmode="group", labels={"value": "Score", "dow": "Day"},
                      color_discrete_map={"readiness_score": "#2196F3", "stress_ratio_pct": "#F44336"})
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.subheader("Day summary distribution")
        if "day_summary" in oura_df.columns:
            summary_counts = oura_df["day_summary"].value_counts()
            fig3 = px.pie(values=summary_counts.values, names=summary_counts.index,
                          color_discrete_sequence=px.colors.qualitative.Set2)
            st.plotly_chart(fig3, use_container_width=True)


# ── Tab 2: Work Conditions ────────────────────────────────────────────────────
with tab2:
    st.header("Work Conditions Experiment")

    if work_df.empty:
        st.info("No work log entries yet. Go to **Log Today** tab to start logging.")
    else:
        total = len(work_df)
        wfh_days = (work_df["location"] == "wfh").sum()
        office_days = (work_df["location"] == "office").sum()
        lunch_days = work_df["lunch"].sum()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Days Logged", total)
        c2.metric("WFH Days", wfh_days)
        c3.metric("Office Days", office_days)
        c4.metric("Lunch Taken", f"{lunch_days}/{total}")

        merged = oura_df.merge(work_df, left_on=oura_df["date"].dt.strftime("%Y-%m-%d"),
                               right_on=work_df["date"].dt.strftime("%Y-%m-%d"),
                               how="inner", suffixes=("_oura", "_log"))

        if not merged.empty:
            st.subheader("WFH vs Office — Oura Metrics")
            metrics_to_show = ["readiness_score", "sleep_score", "stress_ratio"]
            metric_labels = {"readiness_score": "Readiness", "sleep_score": "Sleep Score", "stress_ratio": "Stress Ratio"}

            loc_merged = merged[merged["location"].notna()]
            if not loc_merged.empty:
                fig4 = go.Figure()
                for loc, colour in [("wfh", "#4CAF50"), ("office", "#2196F3")]:
                    subset = loc_merged[loc_merged["location"] == loc]
                    for m in metrics_to_show:
                        fig4.add_trace(go.Box(y=subset[m], name=f"{loc.upper()} — {metric_labels[m]}",
                                              marker_color=colour, boxmean=True))
                fig4.update_layout(height=400, showlegend=True)
                st.plotly_chart(fig4, use_container_width=True)

            st.subheader("Lunch vs No Lunch — Next-Day Readiness")
            lunch_merged = merged[merged["lunch"].notna()].copy()
            if not lunch_merged.empty:
                lunch_merged["lunch_label"] = lunch_merged["lunch"].map({True: "Lunch taken", False: "No lunch"})
                fig5 = px.box(lunch_merged, x="lunch_label", y="readiness_score",
                              color="lunch_label",
                              color_discrete_map={"Lunch taken": "#4CAF50", "No lunch": "#F44336"},
                              labels={"readiness_score": "Readiness Score", "lunch_label": ""},
                              points="all")
                st.plotly_chart(fig5, use_container_width=True)

        wc = correlations.get("work_condition_comparison", {})
        if wc and "error" not in wc:
            st.subheader("Summary stats from correlation engine")
            st.json(wc)


# ── Tab 3: Calendar Impact ────────────────────────────────────────────────────
with tab3:
    st.header("Accounting Calendar — Stress Impact")
    st.caption("Does your body's readiness drop before month-end, VAT deadlines, and board packs?")

    cal_impact = correlations.get("calendar_impact", {})
    if cal_impact:
        rows = []
        for metric, vals in cal_impact.items():
            rows.append({
                "Metric": metric.replace("_", " ").title(),
                "In Stress Window": vals.get("in_stress_window_avg"),
                "Baseline": vals.get("baseline_avg"),
                "Delta": vals.get("delta"),
            })
        cal_df = pd.DataFrame(rows)
        cal_df["Signal"] = cal_df["Delta"].apply(
            lambda d: "🔴 Worse" if d and d < -3 else ("🟢 Better" if d and d > 3 else "🟡 Neutral") if d else "—"
        )
        st.dataframe(cal_df, use_container_width=True)

    oura_with_window = oura_df.copy()
    from accounting_calendar import get_stress_windows
    windows = get_stress_windows()
    oura_with_window["in_stress_window"] = False
    for w in windows:
        mask = (oura_with_window["date"] >= w["window_start"]) & (oura_with_window["date"] <= w["window_end"])
        oura_with_window.loc[mask, "in_stress_window"] = True

    fig6 = go.Figure()
    fig6.add_trace(go.Scatter(x=oura_with_window["date"], y=oura_with_window["readiness_score"],
                              mode="lines", name="Readiness", line=dict(color="#2196F3")))
    for w in windows:
        fig6.add_vrect(x0=w["window_start"], x1=w["window_end"],
                       fillcolor="rgba(244,67,54,0.12)", line_width=0,
                       annotation_text=w["label"].split(":")[0], annotation_position="top left",
                       annotation=dict(font_size=9))
    fig6.update_layout(height=350, yaxis_title="Readiness Score")
    st.plotly_chart(fig6, use_container_width=True)
    st.caption("Red shaded areas = 7 days before accounting deadlines")


# ── Tab 4: Log Today ──────────────────────────────────────────────────────────
with tab4:
    st.header("Log Today's Work Conditions")
    st.caption("Fill this in each evening. Takes 60 seconds.")

    with st.form("work_log_form"):
        log_date = st.date_input("Date", value=date.today())
        location = st.radio("Work location", ["Office", "WFH"], horizontal=True)
        lunch = st.checkbox("Took a proper lunch break (≥30 min away from desk)")
        lunch_dur = st.select_slider("Lunch duration (mins)", options=[15, 30, 45, 60], value=30,
                                     disabled=not lunch)
        commute = st.number_input("Commute time each way (mins) — office only", 0, 120, 45,
                                  disabled=(location == "WFH"))
        meetings = st.number_input("Number of meetings / calls today", 0, 20, 3)
        self_stress = st.slider("Self-reported stress (1=calm, 10=very stressed)", 1, 10, 5)
        energy = st.slider("Self-reported energy (1=drained, 10=high energy)", 1, 10, 5)
        notes = st.text_area("Notes (optional)")
        submitted = st.form_submit_button("Save")

    if submitted:
        entries = json.loads(WORK_LOG_FILE.read_text()) if WORK_LOG_FILE.exists() else []
        date_str = log_date.isoformat()
        entries = [e for e in entries if e["date"] != date_str]
        entries.append({
            "date": date_str,
            "location": location.lower(),
            "lunch": lunch,
            "lunch_duration_mins": lunch_dur if lunch else None,
            "commute_mins_each_way": commute if location == "Office" else None,
            "meetings": meetings,
            "self_stress": self_stress,
            "self_energy": energy,
            "notes": notes or None,
        })
        WORK_LOG_FILE.parent.mkdir(exist_ok=True)
        WORK_LOG_FILE.write_text(json.dumps(sorted(entries, key=lambda x: x["date"]), indent=2))
        st.success(f"Logged {date_str}")
        st.rerun()

    if not work_df.empty:
        st.divider()
        st.subheader("Recent entries")
        display_df = work_df.sort_values("date", ascending=False).head(10)
        st.dataframe(display_df[["date", "location", "lunch", "meetings", "self_stress", "self_energy"]],
                     use_container_width=True)


# ── Tab 5: AI Insight ─────────────────────────────────────────────────────────
with tab5:
    st.header("🤖 Claude Insight Narrative")
    st.caption("AI-generated plain-English interpretation of your data patterns.")

    if not os.getenv("ANTHROPIC_API_KEY"):
        st.warning("Set ANTHROPIC_API_KEY in .env to generate insights.")
    else:
        if st.button("Generate Insight", type="primary"):
            with st.spinner("Claude is reading your data..."):
                try:
                    narrative = generate_narrative(oura_df, correlations)
                    st.markdown(narrative)
                    insight_file = DATA_DIR / "latest_insight.txt"
                    insight_file.write_text(narrative)
                    st.caption(f"Insight saved to {insight_file}")
                except Exception as e:
                    st.error(f"Error: {e}")

        insight_file = DATA_DIR / "latest_insight.txt"
        if insight_file.exists():
            st.divider()
            st.caption("Last generated insight:")
            st.markdown(insight_file.read_text())
