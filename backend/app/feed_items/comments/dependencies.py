# AI declaration: 50% or more AI-generated
"""Route dependencies for comments."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.feed_items.comments.repository import CommentRepository
from app.feed_items.comments.service import CommentService


def get_comment_service(
    session: Annotated[Session, Depends(get_session, scope="function")],
) -> CommentService:
    return CommentService(CommentRepository(session))
