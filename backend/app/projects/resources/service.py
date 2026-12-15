# AI declaration: Below 50% AI-generated
import uuid

from fastapi import BackgroundTasks

from app.media.enums import UploadKind
from app.media.service import StoredObjectLocation, UploadService
from app.projects.project.exceptions import ProjectNotFoundError, ProjectNotOwnedError
from app.projects.project.repository import ProjectRepository
from app.projects.resources.exceptions import (
    ResourceLinkNotFoundError,
    ResourceNotFoundError,
)
from app.projects.resources.models import ProjectResource, ProjectResourceLink
from app.projects.resources.repository import ResourceLinkRepository, ResourceRepository
from app.projects.resources.schemas import (
    ResourceCreate,
    ResourceDownload,
    ResourceEdit,
    ResourceLinkCreate,
    ResourceLinkRead,
    ResourceRead,
)


class ResourceService:
    def __init__(
        self,
        repository: ResourceRepository,
        project_repository: ProjectRepository,
        upload_service: UploadService,
    ):
        self._repo = repository
        self._project_repo = project_repository
        self._upload_service = upload_service

    def create(
        self,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
        data: ResourceCreate,
    ) -> ResourceRead:
        """Attach a verified upload to a project the user owns."""
        self._require_owned_project(project_id, user_id)

        asset = self._upload_service.claim_attachable_asset(
            user_id, data.upload_id, UploadKind.RESOURCE
        )
        resource = self._repo.add(
            ProjectResource(
                project_id=project_id,
                file_asset=asset,
                title=data.title or asset.filename,
                description=data.description or "",
            )
        )
        return self._to_read(resource)

    def edit(
        self,
        project_id: uuid.UUID,
        resource_id: uuid.UUID,
        user_id: uuid.UUID,
        data: ResourceEdit,
    ) -> ResourceRead:
        """Change a resource on a project the user owns.

        A resource that isn't on this project is reported as not found, so a
        resource can't be edited through a different project's URL.
        """
        self._require_owned_project(project_id, user_id)

        resource = self._repo.get_for_project(project_id, resource_id)
        if resource is None:
            raise ResourceNotFoundError(resource_id)

        if "description" in data.model_fields_set:
            resource.description = data.description or ""
        self._repo.flush()
        return self._to_read(resource)

    def delete(
        self,
        project_id: uuid.UUID,
        resource_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> list[StoredObjectLocation]:
        """Remove a resource from a project the user owns and return stored keys."""
        self._require_owned_project(project_id, user_id)

        resource = self._repo.get_for_project(project_id, resource_id)
        if resource is None:
            raise ResourceNotFoundError(resource_id)

        return self._upload_service.delete_asset(resource.file_asset)

    def schedule_asset_cleanup(
        self,
        background_tasks: BackgroundTasks,
        locations: list[StoredObjectLocation],
    ) -> None:
        if locations:
            background_tasks.add_task(
                self._upload_service.delete_stored_objects,
                locations,
            )

    def list(
        self, project_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> list[ResourceRead]:
        """A project's resources, with the same visibility rule as its updates."""
        self._require_visible_project(project_id, viewer_id)
        return [
            self._to_read(resource)
            for resource in self._repo.list_for_project(project_id)
        ]

    def download(
        self,
        project_id: uuid.UUID,
        resource_id: uuid.UUID,
        viewer_id: uuid.UUID | None,
    ) -> ResourceDownload:
        self._require_visible_project(project_id, viewer_id)
        resource = self._repo.get_for_project(project_id, resource_id)
        if resource is None:
            raise ResourceNotFoundError(resource_id)

        return ResourceDownload(
            download_url=self._upload_service.original_download_url(resource.file_asset)
        )

    def _require_owned_project(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        project = self._project_repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != user_id:
            raise ProjectNotOwnedError(project_id)

    def _require_visible_project(
        self, project_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> None:
        """Require a project that the viewer can see.

        A project the viewer may not see is reported as not found, so its
        existence isn't leaked.
        """
        project = self._project_repo.get(project_id)
        if project is None or not (project.public or project.author_id == viewer_id):
            raise ProjectNotFoundError(project_id)

    @staticmethod
    def _to_read(resource: ProjectResource) -> ResourceRead:
        asset = resource.file_asset
        return ResourceRead(
            id=resource.id,
            project_id=resource.project_id,
            title=resource.title,
            description=resource.description,
            created_at=resource.created_at,
            filename=asset.filename,
            mime_type=asset.mime_type,
            size=asset.size_bytes,
        )


class ResourceLinkService:
    def __init__(
        self,
        repository: ResourceLinkRepository,
        project_repository: ProjectRepository,
    ):
        self._repo = repository
        self._project_repo = project_repository

    def create(
        self,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
        data: ResourceLinkCreate,
    ) -> ResourceLinkRead:
        self._require_owned_project(project_id, user_id)

        link = self._repo.add(
            ProjectResourceLink(
                project_id=project_id,
                title=data.title,
                url=str(data.url),
            )
        )
        return self._to_read(link)

    def delete(
        self,
        project_id: uuid.UUID,
        link_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> None:
        self._require_owned_project(project_id, user_id)

        link = self._repo.get_for_project(project_id, link_id)
        if link is None:
            raise ResourceLinkNotFoundError(link_id)

        self._repo.delete(link)

    def _require_owned_project(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        project = self._project_repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != user_id:
            raise ProjectNotOwnedError(project_id)

    def list(
        self, project_id: uuid.UUID, viewer_id: uuid.UUID | None
    ) -> list[ResourceLinkRead]:
        project = self._project_repo.get(project_id)
        if project is None or not (project.public or project.author_id == viewer_id):
            raise ProjectNotFoundError(project_id)
        return [self._to_read(link) for link in self._repo.list_for_project(project_id)]

    @staticmethod
    def _to_read(link: ProjectResourceLink) -> ResourceLinkRead:
        return ResourceLinkRead(
            id=link.id,
            project_id=link.project_id,
            title=link.title,
            url=link.url,
            created_at=link.created_at,
        )
