"""Student management + enrollment endpoints."""
import asyncio
import os
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import FaceEncoding, Student
from app.schemas import StudentOut, StudentRegisterResponse
from app.services import face_service

router = APIRouter(prefix="/api/v1/students", tags=["students"])

UPLOAD_DIR = os.getenv("FACE_IMAGE_DIR", "./uploaded_faces")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/register", response_model=StudentRegisterResponse, status_code=status.HTTP_201_CREATED)
async def register_student(
    name: str = Form(...),
    roll_number: str = Form(...),
    department: str = Form(...),
    image: UploadFile = File(..., description="Live webcam capture of the student's face"),
    db: AsyncSession = Depends(get_db),
):
    """Register a new student and enroll their facial embedding."""
    existing = await db.execute(select(Student).where(Student.roll_number == roll_number))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Roll number already registered.")

    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Empty image upload.")

    result = await asyncio.to_thread(face_service.extract_face_encoding, image_bytes, True)
    if not result.success:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, detail=result.error)
    if result.quality_warning:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, detail=result.quality_warning)

    # Persist the raw enrollment image for auditing / re-training
    filename = f"{uuid.uuid4()}.jpg"
    image_path = os.path.join(UPLOAD_DIR, filename)
    with open(image_path, "wb") as f:
        f.write(image_bytes)

    student = Student(name=name, roll_number=roll_number, department=department)
    db.add(student)
    await db.flush()  # populate student.id

    face_row = FaceEncoding(
        student_id=student.id,
        embedding=result.embedding,
        image_path=image_path,
    )
    db.add(face_row)
    await db.commit()
    await db.refresh(student)

    return StudentRegisterResponse(
        student=StudentOut.model_validate(student),
        faces_captured=1,
    )


@router.get("", response_model=list[StudentOut])
async def list_students(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).order_by(Student.name))
    return result.scalars().all()


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_student(student_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if student is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Student not found.")
    await db.delete(student)
    await db.commit()
