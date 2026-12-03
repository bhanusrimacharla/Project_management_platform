from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


ProjectStatus = Literal["Active", "Completed", "Archived"]


class UserSummary(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    status: ProjectStatus = "Active"


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    status: ProjectStatus | None = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str | None
    status: str
    owner_id: int
    owner: UserSummary
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectMemberAdd(BaseModel):
    user_id: int | None = None
    email: EmailStr | None = None

    @model_validator(mode="after")
    def require_one_identifier(self):
        if (self.user_id is None) == (self.email is None):
            raise ValueError("Provide either user_id or email.")
        return self


class ProjectMemberResponse(BaseModel):
    project_id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)


class ProjectParticipantResponse(BaseModel):
    project_id: int
    user_id: int
    full_name: str
    email: EmailStr
    role: str
