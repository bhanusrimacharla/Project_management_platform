
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.project import UserSummary


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=1)
    priority: str = Field(default="Medium")
    assignee_id: int | None = None
    due_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    priority: str | None = None
    status: str | None = None
    assignee_id: int | None = None
    due_date: date | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    priority: str
    status: str
    project_id: int
    creator_id: int
    assignee_id: int | None
    creator: UserSummary
    assignee: UserSummary | None
    due_date: date | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskListResponse(BaseModel):
    items: list[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
