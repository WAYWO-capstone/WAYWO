# AI declaration: No substantial AI-generated code
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.discovery.explore import service
from app.discovery.explore.schemas import ProjectSearchResult
from app.projects.project.dependencies import get_optional_current_user_id

router = APIRouter(prefix="/explore")


@router.get("/search", response_model=list[ProjectSearchResult])
def search_projects(
    q: Annotated[
        str,
        Query(description="Keywords to search in titles, summaries, descriptions, and tags."),
    ],
    viewer_id: Annotated[uuid.UUID | None, Depends(get_optional_current_user_id)],
    session: Annotated[Session, Depends(get_session, scope="function")],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProjectSearchResult]:
    """Return a page of matching projects in relevance order."""
    return service.search_projects(session, q, viewer_id, limit=limit, offset=offset)
