from datetime import datetime, time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.v1.dependencies import require_admin
from app.db.session import get_db
from app.models.models import (
    Attendance,
    AttendanceStatus,
    Employee,
    FaceEmbedding,
    RecognitionLog,
    User,
)
from app.schemas.schemas import FaceEnrollRequest, FaceRecognitionRequest, RecognitionResult
from app.services.face_service import face_service

router = APIRouter()


@router.post("/enroll")
def enroll(
    payload: FaceEnrollRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Create exactly one face ID per employee, or replace it when explicitly requested by an admin."""
    employee = db.query(Employee).filter(Employee.id == payload.employee_id).first()
    if not employee:
        raise HTTPException(404, "Employee not found")

    existing_faces = db.query(FaceEmbedding).filter(FaceEmbedding.employee_id == employee.id).all()
    if existing_faces and not payload.replace_existing:
        raise HTTPException(
            409,
            "This employee already has a face ID. Use replace_existing=true to replace it.",
        )

    image = face_service.decode_base64_image(payload.image_base64)
    embeddings, error = face_service.extract_embeddings(image)
    if error:
        raise HTTPException(400, error)

    for existing in existing_faces:
        db.delete(existing)
    db.flush()
    db.add(FaceEmbedding(employee_id=employee.id, embedding=embeddings[0]))
    db.commit()

    return {
        "message": "Face ID replaced successfully" if existing_faces else "Face enrolled successfully",
        "mock_mode": face_service.using_mock,
        "face_count": 1,
    }


@router.post("/recognize", response_model=RecognitionResult)
def recognize(
    payload: FaceRecognitionRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Recognize one camera frame and automatically mark the matched employee present for today."""
    image = face_service.decode_base64_image(payload.image_base64)
    embeddings, error = face_service.extract_embeddings(image)
    if error:
        raise HTTPException(400, error)

    probe = embeddings[0]
    best_employee = None
    best_score = 0.0
    for employee in db.query(Employee).all():
        for stored in employee.faces[:1]:
            score = face_service.compare_embeddings(probe, stored.embedding)
            if score > best_score:
                best_score, best_employee = score, employee

    is_known = best_employee is not None and best_score >= face_service.match_threshold
    attendance_marked = False
    message = "Unknown face"

    if is_known:
        now = datetime.utcnow()
        start = datetime.combine(now.date(), time.min)
        existing = (
            db.query(Attendance)
            .filter(Attendance.employee_id == best_employee.id, Attendance.date >= start)
            .first()
        )
        if not existing:
            db.add(
                Attendance(
                    employee_id=best_employee.id,
                    check_in=now,
                    status=AttendanceStatus.PRESENT,
                    confidence=best_score,
                    device_id=payload.device_id,
                )
            )
            attendance_marked = True
            message = "Check-in recorded"
        else:
            message = "Already checked in"

    db.add(
        RecognitionLog(
            employee_id=best_employee.id if is_known else None,
            confidence=best_score,
            is_known=is_known,
            device_id=payload.device_id,
        )
    )
    db.commit()

    return RecognitionResult(
        employee_id=best_employee.id if is_known else None,
        name=best_employee.user.full_name if is_known else "Unknown",
        confidence=best_score,
        is_known=is_known,
        attendance_marked=attendance_marked,
        message=message,
    )
