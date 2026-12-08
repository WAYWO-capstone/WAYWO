# AI declaration: No substantial AI-generated code
"""Request and response schemas for comments."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.projects.project.schemas import ProjectAuthorRead


class CommentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str


class CommentAuthorRead(ProjectAuthorRead):
    id: uuid.UUID


class CommentRead(BaseModel):
    id: uuid.UUID
    update_id: uuid.UUID
    project_id: uuid.UUID
    author_id: uuid.UUID
    body: str
    created_at: datetime
    is_mine: bool
    author: CommentAuthorRead
    responses: list["CommentRead"] = Field(default_factory=list)
