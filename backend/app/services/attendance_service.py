from sqlalchemy.orm import Session
from datetime import datetime, time
from app.models.models import Attendance, AttendanceStatus, Employee
from sqlalchemy import and_

class AttendanceService:
    @staticmethod
    def mark_attendance(db: Session, employee_id: int, confidence: float, device_id: str = "webcam"):
        today = datetime.now().date()
        start_of_day = datetime.combine(today, time.min)
        end_of_day = datetime.combine(today, time.max)
        
        # Check if already marked today
        existing = db.query(Attendance).filter(
            and_(
                Attendance.employee_id == employee_id,
                Attendance.date >= start_of_day,
                Attendance.date <= end_of_day
            )
        ).first()
        
        if existing:
            # If already checked in, maybe update check-out
            # Simple logic: first detection is check-in, subsequent (after some time) is check-out
            time_diff = (datetime.now() - existing.check_in).total_seconds() / 60
            if time_diff > 30: # At least 30 mins between check-in and check-out
                existing.check_out = datetime.now()
                db.commit()
                db.refresh(existing)
                return existing, "Check-out recorded"
            return existing, "Already checked in"

        # New attendance record
        status = AttendanceStatus.PRESENT
        now = datetime.now()
        
        # Simple late logic: if after 9:30 AM
        if now.time() > time(9, 30):
            status = AttendanceStatus.LATE
            
        new_attendance = Attendance(
            employee_id=employee_id,
            check_in=now,
            status=status,
            confidence=confidence,
            device_id=device_id
        )
        
        db.add(new_attendance)
        db.commit()
        db.refresh(new_attendance)
        return new_attendance, "Check-in recorded"

attendance_service = AttendanceService()
