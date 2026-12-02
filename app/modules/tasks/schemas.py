from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200, examples=["Настроить Alembic-миграции"])
    description: str | None = Field(None, max_length=2000, examples=["Создать initial-миграцию для PostgreSQL"])
    project_id: int = Field(..., gt=0, examples=[1])
    status: Literal["todo", "in_progress", "done"] = Field("todo", examples=["todo"])

class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=200)
    description: str | None = Field(None, max_length=2000)
    status: Literal["todo", "in_progress", "done"] | None = None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: str
    project_id: int
    assignee_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
