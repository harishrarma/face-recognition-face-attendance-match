from datetime import datetime, time

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.dependencies import require_admin
from app.db.session import get_db
from app.models.models import Attendance, Employee, User

router = APIRouter()


@router.get("/summary")
def summary(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    start = datetime.combine(datetime.utcnow().date(), time.min)
    total_employees = db.query(Employee).count()
    present_today = db.query(Attendance).filter(Attendance.date >= start).count()
    return {"total_employees": total_employees, "present_today": present_today, "absent_today": max(total_employees - present_today, 0), "late_today": db.query(Attendance).filter(Attendance.date >= start, Attendance.status == "LATE").count()}
