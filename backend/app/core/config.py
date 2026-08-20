import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    PROJECT_NAME: str = "Face Recognition Attendance System"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    SQLALCHEMY_DATABASE_URI: str = f"sqlite:///{BASE_DIR / 'face_attendance.db'}"
    RECOGNITION_THRESHOLD: float = 0.6
    LIVENESS_THRESHOLD: float = 0.5
    FACE_ENROLL_IMAGES: int = 20
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")
    FACE_DATA_DIR: str = str(BASE_DIR / "face_data")
    model_config = SettingsConfigDict(case_sensitive=True, env_file=".env", extra="ignore")


settings = Settings()
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.FACE_DATA_DIR).mkdir(parents=True, exist_ok=True)
