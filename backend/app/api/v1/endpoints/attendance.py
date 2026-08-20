from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.dependencies import require_admin
from app.db.session import get_db
from app.models.models import Attendance, User
from app.schemas.schemas import AttendanceOut

router = APIRouter()


def serialize(row: Attendance) -> dict:
    return {"id": row.id, "employee_id": row.employee_id, "employee_name": row.employee.user.full_name if row.employee and row.employee.user else None, "employee_code": row.employee.employee_id if row.employee else None, "date": row.date, "check_in": row.check_in, "check_out": row.check_out, "status": row.status, "confidence": row.confidence, "device_id": row.device_id}


@router.get("", response_model=List[AttendanceOut])
def list_attendance(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return [serialize(row) for row in db.query(Attendance).order_by(Attendance.date.desc()).limit(limit).all()]


@router.post("/manual", response_model=AttendanceOut)
def manual_attendance(employee_id: int, status: str = "present", db: Session = Depends(get_db), _: User = Depends(require_admin)):
    row = Attendance(employee_id=employee_id, status=status, check_in=datetime.utcnow(), confidence=1.0, device_id="admin")
    db.add(row)
    db.commit()
    db.refresh(row)
    return serialize(row)
