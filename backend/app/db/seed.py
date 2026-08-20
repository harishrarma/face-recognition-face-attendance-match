from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.models import Employee, User, UserRole


def seed_admin():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@example.com").first()
        if not admin:
            admin = User(
                email="admin@example.com",
                full_name="System Admin",
                hashed_password=get_password_hash("admin123"),
                role=UserRole.ADMIN,
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
        if not db.query(Employee).filter(Employee.user_id == admin.id).first():
            db.add(Employee(
                user_id=admin.id,
                employee_id="EMP001",
                department="Management",
                designation="Administrator",
            ))
            db.commit()
    finally:
        db.close()


def seed_db():
    seed_admin()


if __name__ == "__main__":
    seed_admin()
