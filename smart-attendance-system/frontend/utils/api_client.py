"""Thin wrapper around the FastAPI backend used by all Streamlit pages."""
import os
from typing import Optional

import requests
import streamlit as st

BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
TIMEOUT = 15


def _handle(resp: requests.Response) -> dict | list:
    if resp.status_code >= 400:
        try:
            detail = resp.json().get("detail", resp.text)
        except Exception:  # noqa: BLE001
            detail = resp.text
        raise RuntimeError(f"[{resp.status_code}] {detail}")
    return resp.json()


def register_student(name: str, roll_number: str, department: str, image_bytes: bytes) -> dict:
    files = {"image": ("capture.jpg", image_bytes, "image/jpeg")}
    data = {"name": name, "roll_number": roll_number, "department": department}
    resp = requests.post(f"{BASE_URL}/api/v1/students/register", data=data, files=files, timeout=TIMEOUT)
    return _handle(resp)


def list_students() -> list:
    resp = requests.get(f"{BASE_URL}/api/v1/students", timeout=TIMEOUT)
    return _handle(resp)


def verify_and_mark(image_bytes: bytes) -> dict:
    files = {"image": ("frame.jpg", image_bytes, "image/jpeg")}
    resp = requests.post(f"{BASE_URL}/api/v1/attendance/verify-and-mark", files=files, timeout=TIMEOUT)
    return _handle(resp)


def get_today_attendance() -> list:
    resp = requests.get(f"{BASE_URL}/api/v1/attendance/today", timeout=TIMEOUT)
    return _handle(resp)


def get_attendance_logs(date_from=None, date_to=None, department: Optional[str] = None) -> list:
    params = {}
    if date_from:
        params["date_from"] = str(date_from)
    if date_to:
        params["date_to"] = str(date_to)
    if department:
        params["department"] = department
    resp = requests.get(f"{BASE_URL}/api/v1/attendance/logs", params=params, timeout=TIMEOUT)
    return _handle(resp)


def get_analytics() -> dict:
    resp = requests.get(f"{BASE_URL}/api/v1/attendance/analytics", timeout=TIMEOUT)
    return _handle(resp)


def export_report_url(date_from=None, date_to=None, department: Optional[str] = None, file_format: str = "csv") -> str:
    params = []
    if date_from:
        params.append(f"date_from={date_from}")
    if date_to:
        params.append(f"date_to={date_to}")
    if department:
        params.append(f"department={department}")
    params.append(f"file_format={file_format}")
    return f"{BASE_URL}/api/v1/reports/export?{'&'.join(params)}"


def download_report_bytes(date_from=None, date_to=None, department: Optional[str] = None, file_format: str = "csv") -> bytes:
    url = export_report_url(date_from, date_to, department, file_format)
    resp = requests.get(url, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.content


@st.cache_data(ttl=5)
def cached_analytics() -> dict:
    return get_analytics()
