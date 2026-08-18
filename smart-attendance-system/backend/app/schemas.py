"""Pydantic (v2) request/response schemas."""
from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AttendanceStatusEnum(str, Enum):
    PRESENT = "PRESENT"
    LATE = "LATE"
    ABSENT = "ABSENT"


# ---------- Students ----------

class StudentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    roll_number: str = Field(..., min_length=1, max_length=50)
    department: str = Field(..., min_length=1, max_length=120)


class StudentOut(StudentBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    created_at: datetime


class StudentRegisterResponse(BaseModel):
    student: StudentOut
    message: str = "Student registered successfully."
    faces_captured: int


# ---------- Attendance ----------

class AttendanceVerifyResponse(BaseModel):
    matched: bool
    student: Optional[StudentOut] = None
    confidence_score: Optional[float] = None
    status: Optional[AttendanceStatusEnum] = None
    already_marked_today: bool = False
    message: str


class AttendanceLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    student_id: str
    student_name: str
    roll_number: str
    department: str
    timestamp: datetime
    date: date
    status: AttendanceStatusEnum
    confidence_score: float


# ---------- Analytics ----------

class DepartmentTurnout(BaseModel):
    department: str
    total_students: int
    present_today: int
    turnout_pct: float


class DailyTrendPoint(BaseModel):
    date: date
    present_count: int


class AnalyticsResponse(BaseModel):
    total_students: int
    present_today: int
    absent_today: int
    late_today: int
    attendance_rate_pct: float
    department_breakdown: list[DepartmentTurnout]
    weekly_trend: list[DailyTrendPoint]
