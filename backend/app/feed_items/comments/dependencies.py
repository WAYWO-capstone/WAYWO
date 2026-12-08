# AI declaration: No substantial AI-generated code
"""Route dependencies for comments."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.feed_items.comments.repository import CommentRepository
from app.feed_items.comments.service import CommentService
from app.projects.project.repository import ProjectRepository
from app.projects.updates.repository import UpdateRepository


def get_comment_service(
    session: Annotated[Session, Depends(get_session, scope="function")],
) -> CommentService:
    return CommentService(
        CommentRepository(session), UpdateRepository(session), ProjectRepository(session)
    )
