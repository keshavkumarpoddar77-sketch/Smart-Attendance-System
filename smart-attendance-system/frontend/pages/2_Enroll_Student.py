"""Enrollment — register a new student with a live webcam face capture."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from utils import api_client

st.set_page_config(page_title="Enroll Student", page_icon="📝", layout="centered")
st.title("📝 Enroll Student")
st.caption("Capture a clear, well-lit, front-facing photo for reliable recognition later.")

with st.form("enroll_form", clear_on_submit=False):
    name = st.text_input("Full Name *")
    roll_number = st.text_input("Roll Number *")
    department = st.text_input("Department *")
    photo = st.camera_input("Capture face photo *")
    submitted = st.form_submit_button("Register Student", type="primary")

if submitted:
    if not (name and roll_number and department and photo):
        st.error("Please fill in all fields and capture a photo before submitting.")
    else:
        with st.spinner("Extracting face embedding and registering student..."):
            try:
                result = api_client.register_student(
                    name=name,
                    roll_number=roll_number,
                    department=department,
                    image_bytes=photo.getvalue(),
                )
                st.success(result["message"])
                st.json(result["student"])
                st.cache_data.clear()
            except RuntimeError as exc:
                st.error(f"Registration failed: {exc}")
            except Exception as exc:  # noqa: BLE001
                st.error(f"Unexpected error: {exc}")

st.divider()
st.subheader("Enrolled Students")
try:
    students = api_client.list_students()
    if students:
        st.dataframe(students, use_container_width=True, hide_index=True)
    else:
        st.info("No students enrolled yet.")
except Exception as exc:  # noqa: BLE001
    st.warning(f"Could not load student list: {exc}")
