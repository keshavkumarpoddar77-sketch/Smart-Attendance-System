"""Logs & Reports — filterable attendance history with CSV/Excel export."""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from utils import api_client

st.set_page_config(page_title="Logs & Reports", page_icon="📁", layout="wide")
st.title("📁 Logs & Reports")

col1, col2, col3 = st.columns(3)
date_from = col1.date_input("From", value=date.today() - timedelta(days=30))
date_to = col2.date_input("To", value=date.today())

try:
    students = api_client.list_students()
    departments = sorted({s["department"] for s in students})
except Exception:  # noqa: BLE001
    departments = []

department = col3.selectbox("Department", options=["All"] + departments)
department_filter = None if department == "All" else department

try:
    logs = api_client.get_attendance_logs(date_from=date_from, date_to=date_to, department=department_filter)
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not load logs: {exc}")
    logs = []

st.subheader(f"Attendance Records ({len(logs)})")
if logs:
    df = pd.DataFrame(logs)
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("No records found for the selected filters.")

st.divider()
st.subheader("Export")
exp_col1, exp_col2 = st.columns(2)

with exp_col1:
    try:
        csv_bytes = api_client.download_report_bytes(date_from, date_to, department_filter, "csv")
        st.download_button(
            "⬇️ Download CSV",
            data=csv_bytes,
            file_name=f"attendance_{date_from}_{date_to}.csv",
            mime="text/csv",
        )
    except Exception as exc:  # noqa: BLE001
        st.warning(f"CSV export unavailable: {exc}")

with exp_col2:
    try:
        xlsx_bytes = api_client.download_report_bytes(date_from, date_to, department_filter, "xlsx")
        st.download_button(
            "⬇️ Download Excel",
            data=xlsx_bytes,
            file_name=f"attendance_{date_from}_{date_to}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as exc:  # noqa: BLE001
        st.warning(f"Excel export unavailable: {exc}")
