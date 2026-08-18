"""Live Attendance — capture a frame and verify/mark attendance via face match."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from utils import api_client

st.set_page_config(page_title="Live Attendance", page_icon="📷", layout="centered")
st.title("📷 Live Attendance")
st.caption(
    "Look at the camera and capture a frame. The system will match it against "
    "enrolled faces and log attendance automatically."
)

st.info(
    "💡 Tip: For a continuous streaming experience (auto-capture every few seconds), "
    "swap `st.camera_input` below for `streamlit-webrtc` and call "
    "`api_client.verify_and_mark()` on each incoming frame."
)

frame = st.camera_input("Capture your face to mark attendance")

if frame is not None:
    with st.spinner("Verifying identity..."):
        try:
            result = api_client.verify_and_mark(frame.getvalue())
        except Exception as exc:  # noqa: BLE001
            st.error(f"Verification request failed: {exc}")
            result = None

    if result:
        if result["matched"] and not result["already_marked_today"]:
            st.success(result["message"])
            c1, c2, c3 = st.columns(3)
            c1.metric("Student", result["student"]["name"])
            c2.metric("Status", result["status"])
            c3.metric("Confidence", f"{result['confidence_score']}%")
            st.balloons()
            st.cache_data.clear()
        elif result["matched"] and result["already_marked_today"]:
            st.warning(result["message"])
        else:
            st.error(result["message"])

st.divider()
st.subheader("Today's Attendance")
try:
    logs = api_client.get_today_attendance()
    if logs:
        st.dataframe(logs, use_container_width=True, hide_index=True)
    else:
        st.info("No attendance marked yet today.")
except Exception as exc:  # noqa: BLE001
    st.warning(f"Could not load today's logs: {exc}")
