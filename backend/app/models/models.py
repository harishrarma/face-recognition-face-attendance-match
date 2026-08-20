import enum

from sqlalchemy import Boolean, Column, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base_class import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    HR = "hr"
    TEACHER = "teacher"
    EMPLOYEE = "employee"
    STUDENT = "student"


class AttendanceStatus(str, enum.Enum):
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"
    LEAVE = "leave"


class User(Base):
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.EMPLOYEE, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    employee_profile = relationship("Employee", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Employee(Base):
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), unique=True, nullable=False)
    employee_id = Column(String(50), unique=True, index=True, nullable=False)
    department = Column(String(100))
    designation = Column(String(100))
    phone = Column(String(20))
    address = Column(Text)
    photo_path = Column(String(255))
    user = relationship("User", back_populates="employee_profile")
    faces = relationship("FaceEmbedding", back_populates="employee", cascade="all, delete-orphan")
    attendance = relationship("Attendance", back_populates="employee", cascade="all, delete-orphan")


class FaceEmbedding(Base):
    __table_args__ = (UniqueConstraint("employee_id", name="uq_face_embedding_employee"),)
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employee.id"), nullable=False)
    embedding = Column(JSON, nullable=False)
    image_path = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    employee = relationship("Employee", back_populates="faces")


class Attendance(Base):
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employee.id"), nullable=False)
    date = Column(DateTime(timezone=True), server_default=func.now())
    check_in = Column(DateTime(timezone=True))
    check_out = Column(DateTime(timezone=True))
    status = Column(Enum(AttendanceStatus), default=AttendanceStatus.PRESENT, nullable=False)
    confidence = Column(Float)
    device_id = Column(String(100), default="webcam")
    employee = relationship("Employee", back_populates="attendance")


class RecognitionLog(Base):
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    employee_id = Column(Integer, ForeignKey("employee.id"), nullable=True)
    confidence = Column(Float)
    image_snapshot = Column(String(255))
    is_known = Column(Boolean, default=False)
    device_id = Column(String(100))
