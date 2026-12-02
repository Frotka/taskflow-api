from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr = Field(..., examples=["dev@taskflow.ru"])
    full_name: str = Field(..., min_length=2, max_length=150, examples=["Никита Котельников"])
    password: str = Field(..., min_length=6, max_length=100, examples=["StrongPass123"])

class UserRoleUpdate(BaseModel):
    role: Literal["user", "admin"] = Field(..., examples=["admin"])

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
