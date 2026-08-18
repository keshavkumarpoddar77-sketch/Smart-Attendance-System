"""FastAPI application entrypoint for the Smart Attendance System."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routes.attendance import reports_router, router as attendance_router
from app.routes.students import router as students_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Smart Attendance System",
    description="Face-recognition based attendance tracking API.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students_router)
app.include_router(attendance_router)
app.include_router(reports_router)


@app.get("/", tags=["health"])
async def health_check():
    return {"status": "ok", "service": "smart-attendance-backend"}
