# AI declaration: 50% or more AI-generated
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.feed_items.comments.exceptions import (
    InvalidCommentBodyError,
    ProjectCommentsClosedError,
)
from app.feed_items.comments.schemas import CommentCreate, CommentRead
from app.projects.project.dependencies import get_current_user_id, get_optional_current_user_id
from app.projects.updates.dependencies import get_update_service
from app.projects.updates.exceptions import UpdateNotFoundError
from app.projects.updates.service import UpdateService

router = APIRouter(prefix="/updates", tags=["comments"])


@router.get(
    "/{update_id}/comments",
    responses={404: {"description": "Update does not exist or is not visible"}},
)
def list_update_comments(
    update_id: uuid.UUID,
    viewer_id: Annotated[uuid.UUID | None, Depends(get_optional_current_user_id)],
    service: Annotated[UpdateService, Depends(get_update_service)],
) -> list[CommentRead]:
    try:
        return service.list_comments(update_id, viewer_id)
    except UpdateNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Update not found") from exc


@router.post(
    "/{update_id}/comments",
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"description": "Comment body is blank, too long, or contains a null character"},
        401: {"description": "Authentication required"},
        403: {"description": "Project does not accept comments"},
        404: {"description": "Update does not exist or is not visible"},
    },
)
def create_update_comment(
    update_id: uuid.UUID,
    payload: CommentCreate,
    author_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[UpdateService, Depends(get_update_service)],
) -> CommentRead:
    try:
        return service.create_comment(update_id, author_id, payload.body)
    except UpdateNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Update not found") from exc
    except ProjectCommentsClosedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except InvalidCommentBodyError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
