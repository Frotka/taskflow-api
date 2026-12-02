from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.schemas import TokenResponse
from app.modules.auth.service import authenticate_user
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserResponse
from app.modules.users.service import create_user

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Регистрация нового пользователя")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, payload, role="user")

@router.post("/login", response_model=TokenResponse, summary="Вход (OAuth2 Password Flow) с выдачей JWT")
@limiter.limit("5/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    token = authenticate_user(db, email=form_data.username, password=form_data.password)
    return TokenResponse(access_token=token)

@router.get("/me", response_model=UserResponse, summary="Профиль текущего пользователя")
def read_me(current_user: User = Depends(get_current_user)):
    return current_user
