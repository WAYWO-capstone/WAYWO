# AI declaration: Below 50% AI-generated
"""Project banner persistence and presigned URLs."""

import uuid

from fastapi import BackgroundTasks

from app.media.enums import UploadKind
from app.media.kinds import PROJECT_BANNER_VARIANT, UPLOAD_KINDS, variant_key
from app.media.models import FileAsset
from app.media.service import ObjectStorage, StoredObjectLocation, UploadService
from app.projects.project.exceptions import (
    ProjectNotFoundError,
    ProjectNotOwnedError,
)
from app.projects.project.models import Project
from app.projects.project.repository import ProjectRepository
from app.projects.project.schemas import ProjectBannerRead, ProjectBannerUpdate


def project_banner_read(
    project: Project,
    asset: FileAsset | None,
    storage: ObjectStorage,
) -> ProjectBannerRead | None:
    if project.banner_file_asset_id is None:
        return None
    if asset is None:
        raise RuntimeError("Project banner data is incomplete")

    bucket = UPLOAD_KINDS[UploadKind.PROJECT_BANNER].bucket
    image_url = storage.presign_get(
        bucket,
        variant_key(asset.storage_key, PROJECT_BANNER_VARIANT),
        asset.filename,
        inline=True,
        content_type="image/webp",
    )
    return ProjectBannerRead(image_url=image_url)


class ProjectBannerService:
    def __init__(
        self,
        repository: ProjectRepository,
        upload_service: UploadService,
        storage: ObjectStorage,
    ) -> None:
        self._repo = repository
        self._upload_service = upload_service
        self._storage = storage

    def update(
        self,
        project_id: uuid.UUID,
        owner_id: uuid.UUID,
        data: ProjectBannerUpdate,
    ) -> tuple[ProjectBannerRead, list[StoredObjectLocation]]:
        project = self._repo.get_for_update(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != owner_id:
            raise ProjectNotOwnedError(project_id)

        asset = self._upload_service.claim_attachable_asset(
            owner_id, data.upload_id, UploadKind.PROJECT_BANNER
        )
        old_asset = (
            self._repo.get_file_asset(project.banner_file_asset_id)
            if project.banner_file_asset_id is not None
            else None
        )

        project.banner_file_asset_id = asset.id
        self._repo.update(project)

        locations: list[StoredObjectLocation] = []
        if old_asset is not None and old_asset.id != asset.id:
            locations.extend(self._upload_service.delete_asset(old_asset))

        banner = project_banner_read(project, asset, self._storage)
        if banner is None:
            raise RuntimeError("Updated project banner could not be read")
        return banner, locations

    def remove(
        self, project_id: uuid.UUID, owner_id: uuid.UUID
    ) -> list[StoredObjectLocation]:
        project = self._repo.get_for_update(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != owner_id:
            raise ProjectNotOwnedError(project_id)

        locations: list[StoredObjectLocation] = []
        if project.banner_file_asset_id is not None:
            asset = self._repo.get_file_asset(project.banner_file_asset_id)
            project.banner_file_asset_id = None
            self._repo.update(project)
            if asset is not None:
                locations = self._upload_service.delete_asset(asset)
        return locations

    def schedule_cleanup(
        self,
        background_tasks: BackgroundTasks,
        locations: list[StoredObjectLocation],
    ) -> None:
        if locations:
            background_tasks.add_task(
                self._upload_service.delete_stored_objects,
                locations,
            )
