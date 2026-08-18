"""Dashboard — real-time KPIs and attendance trends."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import api_client

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
st.title("📊 Dashboard")

refresh = st.button("🔄 Refresh")
if refresh:
    st.cache_data.clear()

try:
    analytics = api_client.cached_analytics()
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not load analytics: {exc}")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Enrolled", analytics["total_students"])
col2.metric("Present Today", analytics["present_today"])
col3.metric("Late Today", analytics["late_today"])
col4.metric("Absent Today", analytics["absent_today"])

st.metric("Attendance Rate", f"{analytics['attendance_rate_pct']}%")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Department-wise Turnout")
    dept_df = pd.DataFrame(analytics["department_breakdown"])
    if not dept_df.empty:
        fig = px.bar(
            dept_df,
            x="department",
            y="turnout_pct",
            text="turnout_pct",
            labels={"department": "Department", "turnout_pct": "Turnout (%)"},
            color="turnout_pct",
            color_continuous_scale="Blues",
        )
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_layout(yaxis_range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No students enrolled yet.")

with right:
    st.subheader("7-Day Attendance Trend")
    trend_df = pd.DataFrame(analytics["weekly_trend"])
    if not trend_df.empty:
        fig2 = px.line(
            trend_df,
            x="date",
            y="present_count",
            markers=True,
            labels={"date": "Date", "present_count": "Present Count"},
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No attendance history yet.")

st.divider()
st.subheader("Department Breakdown — Detail")
if not dept_df.empty:
    st.dataframe(dept_df, use_container_width=True, hide_index=True)
