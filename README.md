<<<<<<< HEAD
# Face Recognition Attendance System

A runnable face-recognition attendance system with a **FastAPI + SQLite backend** and a **Next.js + Tailwind admin panel**. The project includes JWT authentication, employee CRUD, attendance records, face enrollment, recognition logging, and dashboard metrics.

## Prerequisites

Install **Python 3.10 or newer**, **Node.js 18 or newer**, and npm. InsightFace is optional for local development because the backend includes a deterministic mock fallback when the optional model package cannot be imported.

## Project structure

```text
face-recognition-attendance/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/v1/           # Auth, users, employees, attendance, recognition, reports
│   │   ├── models/           # User, Employee, FaceEmbedding, Attendance, RecognitionLog
│   │   ├── schemas/
│   │   └── services/         # Face service and attendance logic
│   └── requirements.txt
├── frontend/                # Next.js admin panel
│   ├── src/app/login/
│   ├── src/app/dashboard/
│   ├── src/app/employees/
│   ├── src/app/attendance/
│   └── src/app/enrollment/
└── README.md
```

## Run the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend creates `face_attendance.db` in the project root and all SQLAlchemy tables automatically on startup. The API is available at `http://localhost:8000`, and interactive documentation is at `http://localhost:8000/api/v1/docs`.

## Run the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`. The frontend uses `http://localhost:8000/api/v1` by default. To override it, create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Default credentials

The startup seed creates the following administrator account if it does not already exist:

| Field | Value |
|---|---|
| Email | `admin@example.com` |
| Password | `admin123` |

Change the credentials and `SECRET_KEY` before production use.

## Admin panel features

The sidebar provides navigation to the dashboard, employee directory, attendance records, and face enrollment. Employee creation sends a JSON request body to `POST /api/v1/employees`, and the dashboard reads live counts from `GET /api/v1/reports/summary`. Enrollment captures a webcam frame and sends it to `POST /api/v1/recognition/enroll`.

## Backend API notes

The API prefix is `/api/v1`. Login uses FastAPI `OAuth2PasswordRequestForm`, so the client sends `username=<email>&password=<password>` as `application/x-www-form-urlencoded` to `POST /api/v1/auth/login`. The principal models are `User`, `Employee`, `FaceEmbedding`, `Attendance`, and `RecognitionLog`.

The face service first attempts to import and initialize InsightFace. If that optional dependency or its model initialization is unavailable, it falls back to a deterministic mock embedding implementation so the rest of the application remains runnable for development and UI testing. This fallback is not a production-grade biometric recognizer.

## Production considerations

Use a strong `SECRET_KEY`, restrict CORS origins, protect the SQLite file, configure a real migration strategy, and install and validate InsightFace with an appropriate model/runtime before using recognition for real attendance decisions. The included webcam enrollment and recognition routes are intended as a practical development baseline.
=======
# face-recognition-face-attendance-match
here u can fetch the data of present persons of u r orgn.
>>>>>>> f810789a34f270124775bc818d5585b485a09cab
