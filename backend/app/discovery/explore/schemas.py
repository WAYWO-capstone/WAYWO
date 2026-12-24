# AI declaration: No substantial AI-generated code
"""Request and response schemas for explore and search."""

import uuid

from pydantic import BaseModel

from app.projects.project.enums import ProjectStatus


class ProjectSearchResult(BaseModel):
    id: uuid.UUID
    title: str
    summary: str
    category: str
    status: ProjectStatus


class ProjectSearchPage(BaseModel):
    items: list[ProjectSearchResult]
    total: int
    limit: int
    offset: int
