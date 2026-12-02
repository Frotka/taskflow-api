from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.users.models import User
from app.modules.users.schemas import UserResponse, UserRoleUpdate
from app.modules.users.service import list_users, update_user_role

router = APIRouter(prefix="/users", tags=["Users (RBAC)"])

@router.get("/", response_model=list[UserResponse], summary="[ADMIN] Список всех пользователей")
def get_all_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    return list_users(db)

@router.patch("/{user_id}/role", response_model=UserResponse, summary="[ADMIN] Изменить роль пользователя")
def change_role(
    user_id: int,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    return update_user_role(db, user_id, payload.role)
