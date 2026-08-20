from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.v1.dependencies import require_admin
from app.core.security import get_password_hash
from app.db.session import get_db
from app.models.models import Employee, User, UserRole
from app.schemas.schemas import EmployeeCreate, EmployeeOut, EmployeeUpdate

router = APIRouter()


def serialize(employee: Employee) -> dict:
    return {
        "id": employee.id,
        "employee_id": employee.employee_id,
        "department": employee.department,
        "designation": employee.designation,
        "phone": employee.phone,
        "address": employee.address,
        "user": employee.user,
        "face_count": len(employee.faces),
    }


@router.get("", response_model=List[EmployeeOut])
def read_employees(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    rows = db.query(Employee).options(joinedload(Employee.user)).order_by(Employee.id.desc()).offset(skip).limit(limit).all()
    return [serialize(row) for row in rows]


@router.get("/{employee_id}", response_model=EmployeeOut)
def read_employee(employee_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    employee = db.query(Employee).options(joinedload(Employee.user)).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(404, "Employee not found")
    return serialize(employee)


@router.post("", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if db.query(Employee).filter(Employee.employee_id == payload.employee_id).first():
        raise HTTPException(409, "Employee ID already exists")
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(409, "Email already exists")
    user = User(email=payload.email, full_name=payload.full_name, hashed_password=get_password_hash(payload.password), role=UserRole.EMPLOYEE)
    db.add(user)
    db.flush()
    employee = Employee(user_id=user.id, employee_id=payload.employee_id, department=payload.department, designation=payload.designation, phone=payload.phone, address=payload.address)
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return serialize(employee)


@router.put("/{employee_id}", response_model=EmployeeOut)
def update_employee(employee_id: int, payload: EmployeeUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    employee = db.query(Employee).options(joinedload(Employee.user)).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(404, "Employee not found")
    values = payload.model_dump(exclude_unset=True)
    for field in ("employee_id", "department", "designation", "phone", "address"):
        if field in values:
            setattr(employee, field, values[field])
    if "full_name" in values:
        employee.user.full_name = values["full_name"]
    if "email" in values:
        employee.user.email = values["email"]
    if "is_active" in values:
        employee.user.is_active = values["is_active"]
    db.commit()
    db.refresh(employee)
    return serialize(employee)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(404, "Employee not found")
    db.delete(employee)
    db.commit()
