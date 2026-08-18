# 🎯 AI Smart Attendance System

Face-recognition based attendance system: **FastAPI** backend (async, SQLAlchemy 2.0,
Alembic-ready) + **Streamlit** frontend, using `face_recognition` (dlib) for 128-d
face embeddings and Euclidean-distance matching.

```text
smart-attendance-system/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + router registration
│   │   ├── database.py          # Async SQLAlchemy engine/session
│   │   ├── models.py            # students / face_encodings / attendance_logs
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── routes/
│   │   │   ├── students.py      # POST /students/register, GET/DELETE students
│   │   │   └── attendance.py    # verify-and-mark, today, logs, analytics, export
│   │   └── services/
│   │       └── face_service.py  # detection, embeddings, matching, liveness
│   ├── alembic/                 # migration scaffold (alembic revision --autogenerate)
│   ├── alembic.ini
│   ├── .env.example
│   └── requirements.txt
└── frontend/
    ├── app.py                   # Streamlit home page
    ├── pages/
    │   ├── 1_Dashboard.py
    │   ├── 2_Enroll_Student.py
    │   ├── 3_Live_Attendance.py
    │   └── 4_Reports.py
    ├── utils/api_client.py      # backend REST wrapper
    └── requirements.txt
```

## 1. Backend setup

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# dlib/face_recognition system prereqs (Ubuntu/Debian example):
#   sudo apt-get install -y cmake libopenblas-dev liblapack-dev build-essential

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Tables are auto-created on startup for convenience (`init_db()` in `database.py`).
For real schema evolution, switch to Alembic:

```bash
export DATABASE_URL_SYNC=sqlite:///./attendance.db   # or a psycopg2 DSN for Postgres
alembic revision --autogenerate -m "init"
alembic upgrade head
```

Swagger docs: `http://localhost:8000/docs`

## 2. Frontend setup

```bash
cd frontend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export BACKEND_URL=http://localhost:8000   # optional, this is the default

streamlit run app.py
```

## 3. Using the system

1. **Enroll Student** — fill in name/roll number/department, capture a clear
   front-facing photo, submit. The backend extracts a 128-d embedding
   (`face_recognition.face_encodings`) and stores it alongside the student record.
2. **Live Attendance** — capture a frame; the backend compares it (Euclidean
   distance, threshold `0.5`) against every stored embedding, logs a
   `PRESENT`/`LATE` record (one per student per day), and returns a match
   confidence score.
3. **Dashboard** — KPIs (enrolled / present / late / absent) plus department
   turnout and a 7-day trend chart.
4. **Logs & Reports** — filter by date range/department, browse in an
   interactive table, export to CSV or Excel.

## Design notes

- **Async everywhere**: FastAPI routes are `async def`; CPU-bound face
  operations (`face_recognition`) run via `asyncio.to_thread` so they never
  block the event loop.
- **Matching**: Euclidean distance on 128-d embeddings, threshold `0.5`
  (see `MATCH_DISTANCE_THRESHOLD` in `face_service.py`); mapped to a 0-100%
  confidence score for the UI.
- **Anti-spoofing**: a lightweight single-frame heuristic (blur/sharpness via
  Laplacian variance + minimum face-size ratio) rejects low-quality or
  flat/printed-photo captures. `verify_multi_frame()` is provided for a
  stronger multi-frame consistency check if you wire up continuous capture
  (e.g. via `streamlit-webrtc`).
- **One attendance record per student per day** is enforced at the DB level
  (`UniqueConstraint` on `student_id, date`); a second scan the same day
  returns `already_marked_today` instead of creating a duplicate.
- **Swap in Postgres** for production by setting `DATABASE_URL` to an
  `postgresql+asyncpg://...` DSN — no code changes required.

## Extending this further

- Add JWT-based auth (admin login) in front of the enrollment/report endpoints.
- Swap `st.camera_input` in *Live Attendance* for `streamlit-webrtc` to get
  true continuous streaming with auto-submit every N seconds.
- Add a dedicated deep-learning liveness model (e.g. blink detection across
  frames) if the heuristic in `face_service.py` isn't robust enough for your
  environment.
