# AI declaration: No substantial AI-generated code
"""Search and ranking business logic."""

import uuid

from sqlalchemy.orm import Session

from app.discovery.explore.repository import find_project_matches
from app.discovery.explore.schemas import ProjectSearchResult


def search_projects(
    session: Session,
    query: str,
    viewer_id: uuid.UUID | None,
    *,
    limit: int,
    offset: int,
) -> list[ProjectSearchResult]:
    keywords = query.replace("\x00", " ").strip()
    if not keywords:
        return []

    return [
        ProjectSearchResult.model_validate(project)
        for project in find_project_matches(
            session, keywords, viewer_id, limit=limit, offset=offset
        )
    ]
