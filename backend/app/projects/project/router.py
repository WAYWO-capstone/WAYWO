import uuid
from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Response,
    status,
)

from app.media.dependencies import get_upload_service
from app.media.exceptions import MediaAttachmentUnavailableError
from app.media.service import UploadService
from app.projects.project.banner_service import ProjectBannerService
from app.projects.project.dependencies import (
    get_current_user_id,
    get_optional_current_user_id,
    get_project_banner_service,
    get_project_service,
)
from app.projects.project.exceptions import (
    CategoryNotFoundError,
    InvalidProjectStatusTransitionError,
    ProjectBannerUnavailableError,
    ProjectNotFoundError,
    ProjectNotOwnedError,
)
from app.projects.project.schemas import (
    CategoryRead,
    ProjectBannerRead,
    ProjectBannerUpdate,
    ProjectCreate,
    ProjectDetailRead,
    ProjectRead,
    ProjectStatusUpdate,
    ProjectUpdate,
)
from app.projects.project.service import ProjectService

router = APIRouter(tags=["projects"])


@router.get("/categories", response_model=list[CategoryRead])
def list_categories(service: ProjectService = Depends(get_project_service)):
    return service.list_categories()


@router.get("/mine/drafts", response_model=list[ProjectRead])
def list_my_drafts(
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    return service.list_private_drafts(current_user_id)


@router.get("/mine/published", response_model=list[ProjectRead])
def list_my_published_projects(
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    return service.list_published_by_author(current_user_id)


@router.get("/mine/archived", response_model=list[ProjectRead])
def list_my_archived_projects(
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    return service.list_archived_by_author(current_user_id)


@router.get("/{project_id}", response_model=ProjectDetailRead)
def get_project(
    project_id: uuid.UUID,
    viewer_id: uuid.UUID | None = Depends(get_optional_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.get_project_for_view(project_id, viewer_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc


@router.get("/{project_id}/banner", response_model=ProjectBannerRead)
def get_project_banner_source(
    project_id: uuid.UUID,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    service: Annotated[
        ProjectBannerService,
        Depends(get_project_banner_service),
    ],
) -> ProjectBannerRead:
    try:
        return service.get_for_owner(project_id, user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "You do not own this project",
        ) from exc
    except ProjectBannerUnavailableError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.put("/{project_id}/banner", response_model=ProjectBannerRead)
def update_project_banner(
    project_id: uuid.UUID,
    payload: ProjectBannerUpdate,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    background_tasks: BackgroundTasks,
    service: Annotated[
        ProjectBannerService,
        Depends(get_project_banner_service),
    ],
) -> ProjectBannerRead:
    try:
        banner, locations = service.update(project_id, user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "You do not own this project",
        ) from exc
    except MediaAttachmentUnavailableError as exc:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This file can't be used as a project banner. Try uploading it again.",
        ) from exc
    except ProjectBannerUnavailableError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
    service.schedule_cleanup(background_tasks, locations)
    return banner


@router.delete(
    "/{project_id}/banner",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_project_banner(
    project_id: uuid.UUID,
    user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
    background_tasks: BackgroundTasks,
    service: Annotated[
        ProjectBannerService,
        Depends(get_project_banner_service),
    ],
) -> Response:
    try:
        locations = service.remove(project_id, user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found") from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "You do not own this project",
        ) from exc
    service.schedule_cleanup(background_tasks, locations)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.create_project(current_user_id, payload)
    except CategoryNotFoundError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.update_project(project_id, current_user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except CategoryNotFoundError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    upload_service: UploadService = Depends(get_upload_service),
    service: ProjectService = Depends(get_project_service),
):
    try:
        locations = service.delete_project(project_id, current_user_id, upload_service)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    if locations:
        background_tasks.add_task(upload_service.delete_stored_objects, locations)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{project_id}/draft", response_model=ProjectRead)
def save_draft(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.save_draft(project_id, current_user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except CategoryNotFoundError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc
    except InvalidProjectStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.patch("/{project_id}/autosave", response_model=ProjectRead)
def autosave_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.autosave_project(project_id, current_user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except CategoryNotFoundError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc
    except InvalidProjectStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.post("/{project_id}/publish", response_model=ProjectRead)
def publish_project(
    project_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.publish_project(project_id, current_user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except InvalidProjectStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.post("/{project_id}/archive", response_model=ProjectRead)
def archive_project(
    project_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.archive_project(project_id, current_user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except InvalidProjectStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.post("/{project_id}/restore", response_model=ProjectRead)
def restore_project(
    project_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.restore_project(project_id, current_user_id)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except InvalidProjectStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.patch("/{project_id}/status", response_model=ProjectRead)
def update_project_status(
    project_id: uuid.UUID,
    payload: ProjectStatusUpdate,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.update_status(project_id, current_user_id, payload)
    except ProjectNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ProjectNotOwnedError as exc:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(exc)) from exc
    except InvalidProjectStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
