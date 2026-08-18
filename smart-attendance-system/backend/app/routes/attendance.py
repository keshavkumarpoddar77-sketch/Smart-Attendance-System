"""Attendance verification, logging, analytics and reporting endpoints."""
import asyncio
import io
from datetime import date, datetime, timedelta

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import AttendanceLog, AttendanceStatus, FaceEncoding, Student
from app.schemas import (
    AnalyticsResponse,
    AttendanceLogOut,
    AttendanceStatusEnum,
    AttendanceVerifyResponse,
    DailyTrendPoint,
    DepartmentTurnout,
    StudentOut,
)
from app.services import face_service

router = APIRouter(prefix="/api/v1/attendance", tags=["attendance"])

# After this hour, a fresh check-in is marked LATE instead of PRESENT.
LATE_CUTOFF_HOUR = 9
LATE_CUTOFF_MINUTE = 30


def _resolve_status(now: datetime) -> AttendanceStatus:
    cutoff = now.replace(hour=LATE_CUTOFF_HOUR, minute=LATE_CUTOFF_MINUTE, second=0, microsecond=0)
    return AttendanceStatus.LATE if now > cutoff else AttendanceStatus.PRESENT


@router.post("/verify-and-mark", response_model=AttendanceVerifyResponse)
async def verify_and_mark(
    image: UploadFile = File(..., description="Captured camera frame"),
    db: AsyncSession = Depends(get_db),
):
    """Match a captured frame against enrolled faces and log attendance."""
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Empty image upload.")

    extraction = await asyncio.to_thread(face_service.extract_face_encoding, image_bytes, True)
    if not extraction.success:
        return AttendanceVerifyResponse(matched=False, message=extraction.error)
    if extraction.quality_warning:
        return AttendanceVerifyResponse(matched=False, message=extraction.quality_warning)

    # Build the gallery of all known embeddings
    result = await db.execute(select(FaceEncoding.student_id, FaceEncoding.embedding))
    gallery = [(row.student_id, row.embedding) for row in result.all()]

    match = await asyncio.to_thread(face_service.find_best_match, extraction.embedding, gallery)
    if not match.matched:
        return AttendanceVerifyResponse(
            matched=False,
            message="Face not recognized. Please register first or try again with better lighting.",
        )

    student_result = await db.execute(select(Student).where(Student.id == match.student_id))
    student = student_result.scalar_one_or_none()
    if student is None:
        return AttendanceVerifyResponse(matched=False, message="Matched student record not found.")

    today = date.today()
    existing_log = await db.execute(
        select(AttendanceLog).where(
            AttendanceLog.student_id == student.id, AttendanceLog.date == today
        )
    )
    existing = existing_log.scalar_one_or_none()
    if existing is not None:
        return AttendanceVerifyResponse(
            matched=True,
            student=StudentOut.model_validate(student),
            confidence_score=match.confidence_score,
            status=AttendanceStatusEnum(existing.status.value),
            already_marked_today=True,
            message=f"{student.name} was already marked {existing.status.value} today at "
                    f"{existing.timestamp.strftime('%H:%M:%S')}.",
        )

    now = datetime.now()
    log_status = _resolve_status(now)
    log = AttendanceLog(
        student_id=student.id,
        date=today,
        status=log_status,
        confidence_score=match.confidence_score,
    )
    db.add(log)
    await db.commit()

    return AttendanceVerifyResponse(
        matched=True,
        student=StudentOut.model_validate(student),
        confidence_score=match.confidence_score,
        status=AttendanceStatusEnum(log_status.value),
        already_marked_today=False,
        message=f"Welcome, {student.name}! Marked {log_status.value} "
                f"({match.confidence_score:.1f}% confidence).",
    )


async def _logs_query(db: AsyncSession, date_from: date, date_to: date, department: str | None):
    stmt = (
        select(AttendanceLog)
        .options(selectinload(AttendanceLog.student))
        .where(AttendanceLog.date >= date_from, AttendanceLog.date <= date_to)
        .order_by(AttendanceLog.timestamp.desc())
    )
    if department:
        stmt = stmt.join(Student).where(Student.department == department)
    result = await db.execute(stmt)
    return result.scalars().all()


def _to_log_out(log: AttendanceLog) -> AttendanceLogOut:
    return AttendanceLogOut(
        id=log.id,
        student_id=log.student_id,
        student_name=log.student.name,
        roll_number=log.student.roll_number,
        department=log.student.department,
        timestamp=log.timestamp,
        date=log.date,
        status=AttendanceStatusEnum(log.status.value),
        confidence_score=log.confidence_score,
    )


@router.get("/today", response_model=list[AttendanceLogOut])
async def get_today_attendance(db: AsyncSession = Depends(get_db)):
    logs = await _logs_query(db, date.today(), date.today(), None)
    return [_to_log_out(log) for log in logs]


@router.get("/logs", response_model=list[AttendanceLogOut])
async def get_attendance_logs(
    date_from: date = Query(default_factory=lambda: date.today() - timedelta(days=30)),
    date_to: date = Query(default_factory=date.today),
    department: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    logs = await _logs_query(db, date_from, date_to, department)
    return [_to_log_out(log) for log in logs]


@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(db: AsyncSession = Depends(get_db)):
    total_students = (await db.execute(select(func.count(Student.id)))).scalar_one()

    today = date.today()
    today_logs = await db.execute(
        select(AttendanceLog).options(selectinload(AttendanceLog.student)).where(AttendanceLog.date == today)
    )
    today_logs = today_logs.scalars().all()

    present_today = sum(1 for l in today_logs if l.status == AttendanceStatus.PRESENT)
    late_today = sum(1 for l in today_logs if l.status == AttendanceStatus.LATE)
    absent_today = max(total_students - len(today_logs), 0)
    attendance_rate = round(((present_today + late_today) / total_students * 100), 2) if total_students else 0.0

    # Department breakdown
    dept_result = await db.execute(select(Student.department, func.count(Student.id)).group_by(Student.department))
    dept_totals = dict(dept_result.all())

    dept_present: dict[str, int] = {}
    for log in today_logs:
        dept_present[log.student.department] = dept_present.get(log.student.department, 0) + 1

    department_breakdown = [
        DepartmentTurnout(
            department=dept,
            total_students=total,
            present_today=dept_present.get(dept, 0),
            turnout_pct=round((dept_present.get(dept, 0) / total * 100), 2) if total else 0.0,
        )
        for dept, total in dept_totals.items()
    ]

    # 7-day trend
    trend_start = today - timedelta(days=6)
    trend_result = await db.execute(
        select(AttendanceLog.date, func.count(AttendanceLog.id))
        .where(AttendanceLog.date >= trend_start, AttendanceLog.date <= today)
        .group_by(AttendanceLog.date)
    )
    trend_map = dict(trend_result.all())
    weekly_trend = [
        DailyTrendPoint(date=trend_start + timedelta(days=i), present_count=trend_map.get(trend_start + timedelta(days=i), 0))
        for i in range(7)
    ]

    return AnalyticsResponse(
        total_students=total_students,
        present_today=present_today,
        absent_today=absent_today,
        late_today=late_today,
        attendance_rate_pct=attendance_rate,
        department_breakdown=department_breakdown,
        weekly_trend=weekly_trend,
    )


reports_router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@reports_router.get("/export")
async def export_report(
    date_from: date = Query(default_factory=lambda: date.today() - timedelta(days=30)),
    date_to: date = Query(default_factory=date.today),
    department: str | None = Query(default=None),
    file_format: str = Query(default="csv", pattern="^(csv|xlsx)$"),
    db: AsyncSession = Depends(get_db),
):
    """Generate a downloadable CSV or Excel attendance report."""
    logs = await _logs_query(db, date_from, date_to, department)
    rows = [_to_log_out(log).model_dump() for log in logs]
    df = pd.DataFrame(rows) if rows else pd.DataFrame(
        columns=["id", "student_id", "student_name", "roll_number", "department", "timestamp", "date", "status", "confidence_score"]
    )

    buffer = io.BytesIO()
    filename = f"attendance_report_{date_from}_{date_to}.{file_format}"

    if file_format == "csv":
        df.to_csv(buffer, index=False)
        media_type = "text/csv"
    else:
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Attendance")
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
