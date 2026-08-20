from fastapi import APIRouter, Depends

from app.api.v1.dependencies import get_current_user
from app.models.models import User
from app.schemas.schemas import UserOut

router = APIRouter()


@router.get("/me", response_model=UserOut)
def read_current_user(user: User = Depends(get_current_user)):
    return user
