# AI declaration: Below 50% AI-generated
import uuid
from dataclasses import dataclass
from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)

from app.media.exceptions import MediaAttachmentUnavailableError
from app.projects.project.dependencies import (
    get_current_user_id,
    get_optional_current_user_id,
)
from app.projects.project.exceptions import ProjectNotFoundError, ProjectNotOwnedError
from app.projects.updates.dependencies import get_update_service
from app.projects.updates.exceptions import (
    DuplicateUpdateReferenceError,
    InvalidUpdateReferenceError,
    InvalidUpdateReferenceTypeError,
    ReferencedUpdateNotFoundError,
    UpdateMediaNotFoundError,
    UpdateNotFoundError,
    UpdateNotOwnedError,
)
from app.projects.updates.schemas import (
    UpdateCreate,
    UpdateEdit,
    UpdateHistoryPage,
    UpdateListOptions,
    UpdateRead,
)
from app.projects.updates.service import UpdateService

router = APIRouter(tags=["project updates"])


def _reference_http_exception(
    exc: (
        ReferencedUpdateNotFoundError
        | InvalidUpdateReferenceError
        | InvalidUpdateReferenceTypeError
        | DuplicateUpdateReferenceError
    ),
) -> HTTPException:
    if isinstance(exc, ReferencedUpdateNotFoundError):
        return HTTPException(
            status.HTTP_404_NOT_FOUND, "Referenced update not found"
        )
    if isinstance(exc, InvalidUpdateReferenceTypeError):
        return HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Solve references must link SOLUTION updates to PROBLEM updates",
        )
    message = (
        "Duplicate update reference"
        if isinstance(exc, DuplicateUpdateReferenceError)
        else "Invalid update reference"
    )
    return HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, message)


@router.post(
    "/{project_id}/updates",
    response_model=UpdateRead,
    status_code=status.HTTP_201_CREATED,
)
def create_project_update(
    project_id: uuid.UUID,
    payload: UpdateCreate,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[UpdateService, Depends(get_update_service)],
) -> UpdateRead:
    try:
        return service.create_project_update(project_id, user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Project not found"
        ) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this project"
        ) from exc
    except MediaAttachmentUnavailableError as exc:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This file can't be added to the update. Try uploading it again.",
        ) from exc
    except (
        ReferencedUpdateNotFoundError,
        InvalidUpdateReferenceError,
        InvalidUpdateReferenceTypeError,
        DuplicateUpdateReferenceError,
    ) as exc:
        raise _reference_http_exception(exc) from exc


@router.get("/{project_id}/updates", response_model=UpdateHistoryPage)
def get_project_history(
    project_id: uuid.UUID,
    user_id: Annotated[uuid.UUID | None, Depends(get_optional_current_user_id)],
    service: Annotated[UpdateService, Depends(get_update_service)],
    options: Annotated[UpdateListOptions, Query()],
) -> UpdateHistoryPage:
    try:
        updates, total = service.list_project_updates(
            project_id,
            user_id,
            options=options,
        )
    except ProjectNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Project not found"
        ) from exc

    return UpdateHistoryPage(
        items=updates,
        total=total,
        limit=options.limit,
        offset=options.offset,
    )


@dataclass
class EditUpdateContext:
    user_id: uuid.UUID
    background_tasks: BackgroundTasks
    service: UpdateService


def get_edit_update_context(
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    background_tasks: BackgroundTasks,
    service: Annotated[UpdateService, Depends(get_update_service)],
) -> EditUpdateContext:
    return EditUpdateContext(user_id, background_tasks, service)


@router.patch(
    "/{project_id}/updates/{update_id}",
    response_model=UpdateRead,
)
def edit_project_update(
    project_id: uuid.UUID,
    update_id: uuid.UUID,
    payload: UpdateEdit,
    context: Annotated[EditUpdateContext, Depends(get_edit_update_context)],
) -> UpdateRead:
    try:
        updated, locations = context.service.edit_project_update(
            project_id, update_id, context.user_id, payload
        )
    except UpdateNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Update not found") from exc
    except UpdateMediaNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Update media not found"
        ) from exc
    except UpdateNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this update"
        ) from exc
    except MediaAttachmentUnavailableError as exc:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This file can't be added to the update. Try uploading it again.",
        ) from exc
    except (
        ReferencedUpdateNotFoundError,
        InvalidUpdateReferenceError,
        InvalidUpdateReferenceTypeError,
        DuplicateUpdateReferenceError,
    ) as exc:
        raise _reference_http_exception(exc) from exc
    context.service.schedule_asset_cleanup(context.background_tasks, locations)
    return updated


@router.delete(
    "/{project_id}/updates/{update_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project_update(
    project_id: uuid.UUID,
    update_id: uuid.UUID,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    background_tasks: BackgroundTasks,
    service: Annotated[UpdateService, Depends(get_update_service)],
) -> Response:
    try:
        locations = service.delete_project_update(project_id, update_id, user_id)
    except UpdateNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Update not found") from exc
    except UpdateNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this update"
        ) from exc
    service.schedule_asset_cleanup(background_tasks, locations)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
