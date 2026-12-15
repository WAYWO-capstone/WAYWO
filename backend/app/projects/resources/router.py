# AI declaration: Below 50% AI-generated
import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status

from app.media.exceptions import MediaAttachmentUnavailableError
from app.projects.project.dependencies import (
    get_current_user_id,
    get_optional_current_user_id,
)
from app.projects.project.exceptions import ProjectNotFoundError, ProjectNotOwnedError
from app.projects.resources.dependencies import (
    get_resource_link_service,
    get_resource_service,
)
from app.projects.resources.exceptions import (
    ResourceLinkNotFoundError,
    ResourceNotFoundError,
)
from app.projects.resources.schemas import (
    ResourceCreate,
    ResourceDownload,
    ResourceEdit,
    ResourceLinkCreate,
    ResourceLinkRead,
    ResourceRead,
)
from app.projects.resources.service import ResourceLinkService, ResourceService

router = APIRouter(tags=["project resources"])


@router.post(
    "/{project_id}/resources",
    response_model=ResourceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_project_resource(
    project_id: uuid.UUID,
    payload: ResourceCreate,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> ResourceRead:
    try:
        return service.create(project_id, user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this project"
        ) from exc
    except MediaAttachmentUnavailableError as exc:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This file can't be added to the project. Try uploading it again.",
        ) from exc


@router.patch(
    "/{project_id}/resources/{resource_id}",
    response_model=ResourceRead,
)
def edit_project_resource(
    project_id: uuid.UUID,
    resource_id: uuid.UUID,
    payload: ResourceEdit,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> ResourceRead:
    try:
        return service.edit(project_id, resource_id, user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this project"
        ) from exc
    except ResourceNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resource not found") from exc


@router.delete(
    "/{project_id}/resources/{resource_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project_resource(
    project_id: uuid.UUID,
    resource_id: uuid.UUID,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    background_tasks: BackgroundTasks,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> Response:
    try:
        locations = service.delete(project_id, resource_id, user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this project"
        ) from exc
    except ResourceNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resource not found") from exc
    service.schedule_asset_cleanup(background_tasks, locations)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{project_id}/resources", response_model=list[ResourceRead])
def list_project_resources(
    project_id: uuid.UUID,
    viewer_id: Annotated[uuid.UUID | None, Depends(get_optional_current_user_id)],
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> list[ResourceRead]:
    try:
        return service.list(project_id, viewer_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc

@router.get(
    "/{project_id}/resources/{resource_id}/download",
    response_model=ResourceDownload,
)
def download_project_resource(
    project_id: uuid.UUID,
    resource_id: uuid.UUID,
    response: Response,
    viewer_id: Annotated[uuid.UUID | None, Depends(get_optional_current_user_id)],
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> ResourceDownload:
    try:
        download = service.download(project_id, resource_id, viewer_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ResourceNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resource not found") from exc

    response.headers["Cache-Control"] = "no-store"
    return download

@router.post(
    "/{project_id}/resources/links",
    response_model=ResourceLinkRead,
    status_code=status.HTTP_201_CREATED,
)
def create_project_resource_link(
    project_id: uuid.UUID,
    payload: ResourceLinkCreate,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[ResourceLinkService, Depends(get_resource_link_service)],
) -> ResourceLinkRead:
    try:
        return service.create(project_id, user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this project"
        ) from exc


@router.get(
    "/{project_id}/resources/links",
    response_model=list[ResourceLinkRead],
)
def list_project_resource_links(
    project_id: uuid.UUID,
    viewer_id: Annotated[uuid.UUID | None, Depends(get_optional_current_user_id)],
    service: Annotated[ResourceLinkService, Depends(get_resource_link_service)],
) -> list[ResourceLinkRead]:
    try:
        return service.list(project_id, viewer_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc


@router.delete(
    "/{project_id}/resources/links/{link_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project_resource_link(
    project_id: uuid.UUID,
    link_id: uuid.UUID,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[ResourceLinkService, Depends(get_resource_link_service)],
) -> Response:
    try:
        service.delete(project_id, link_id, user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "You do not own this project"
        ) from exc
    except ResourceLinkNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Resource link not found"
        ) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
