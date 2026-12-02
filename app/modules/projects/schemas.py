from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150, examples=["Backend"])
    description: str | None = Field(None, max_length=1000, examples=["Финальный проект на FastAPI"])

class ProjectUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=150)
    description: str | None = Field(None, max_length=1000)

class ProjectResponse(BaseModel):
    id: int
    title: str
    description: str | None
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
