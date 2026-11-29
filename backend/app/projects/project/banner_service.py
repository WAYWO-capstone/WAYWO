"""Project banner persistence and crop rendering."""

import uuid
from io import BytesIO

from fastapi import BackgroundTasks

from app.core.config import settings
from app.media.enums import UploadKind, UploadStatus
from app.media.images import (
    IMAGE_PROCESSING_SLOT,
    ImageProcessingError,
    PercentageCrop,
    render_crop,
)
from app.media.kinds import PROJECT_BANNER_VARIANT, UPLOAD_KINDS, variant_key
from app.media.models import FileAsset
from app.media.service import ObjectStorage, StoredObjectLocation, UploadService
from app.projects.project.exceptions import (
    ProjectBannerUnavailableError,
    ProjectNotFoundError,
    ProjectNotOwnedError,
)
from app.projects.project.models import Project
from app.projects.project.repository import ProjectRepository
from app.projects.project.schemas import (
    ProjectBannerCrop,
    ProjectBannerRead,
    ProjectBannerUpdate,
)


def project_banner_read(
    project: Project,
    asset: FileAsset | None,
    source_url: str | None = None,
) -> ProjectBannerRead | None:
    if project.banner_file_asset_id is None:
        return None
    if asset is None or any(
        value is None
        for value in (
            project.banner_crop_x,
            project.banner_crop_y,
            project.banner_crop_width,
            project.banner_crop_height,
        )
    ):
        raise RuntimeError("Project banner data is incomplete")

    base_url = settings.r2_public_base_url.rstrip("/")
    crop_area = ProjectBannerCrop(
        x=project.banner_crop_x,
        y=project.banner_crop_y,
        width=project.banner_crop_width,
        height=project.banner_crop_height,
    )
    return ProjectBannerRead(
        image_url=(
            f"{base_url}/{variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)}"
            f"?crop={crop_area.x:g},{crop_area.y:g},"
            f"{crop_area.width:g},{crop_area.height:g}"
        ),
        source_url=source_url,
        crop_area=crop_area,
    )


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

        old_asset = None
        if data.upload_id is not None:
            asset = self._upload_service.claim_attachable_asset(
                owner_id, data.upload_id, UploadKind.PROJECT_BANNER
            )
            if project.banner_file_asset_id is not None:
                old_asset = self._repo.get_file_asset(project.banner_file_asset_id)
        else:
            if project.banner_file_asset_id is None:
                raise ProjectBannerUnavailableError(
                    "Upload a banner before changing its crop"
                )
            asset = self._repo.get_file_asset(project.banner_file_asset_id)
            if (
                asset is None
                or asset.kind != UploadKind.PROJECT_BANNER
                or asset.status != UploadStatus.READY
            ):
                raise ProjectBannerUnavailableError("The banner source is unavailable")

        source = BytesIO()
        bucket = UPLOAD_KINDS[UploadKind.PROJECT_BANNER].bucket
        self._storage.download_to(bucket, asset.storage_key, source)
        source.seek(0)
        area = data.crop_area
        try:
            with IMAGE_PROCESSING_SLOT:
                cropped = render_crop(
                    source,
                    asset.mime_type,
                    PercentageCrop(
                        x=area.x,
                        y=area.y,
                        width=area.width,
                        height=area.height,
                    ),
                    PROJECT_BANNER_VARIANT.max_side,
                )
        except ImageProcessingError as exc:
            raise ProjectBannerUnavailableError(
                "The banner image couldn't be processed"
            ) from exc

        self._storage.put_object(
            UPLOAD_KINDS[UploadKind.PICTURE].bucket,
            variant_key(asset.storage_key, PROJECT_BANNER_VARIANT),
            cropped,
            "image/webp",
        )
        project.banner_file_asset_id = asset.id
        project.banner_crop_x = area.x
        project.banner_crop_y = area.y
        project.banner_crop_width = area.width
        project.banner_crop_height = area.height
        self._repo.update(project)

        locations: list[StoredObjectLocation] = []
        if old_asset is not None and old_asset.id != asset.id:
            locations.extend(self._upload_service.delete_asset(old_asset))
        banner = self._read_with_source(project, asset)
        if banner is None:
            raise RuntimeError("Updated project banner could not be read")
        return banner, locations

    def get_for_owner(
        self, project_id: uuid.UUID, owner_id: uuid.UUID
    ) -> ProjectBannerRead:
        project = self._repo.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        if project.author_id != owner_id:
            raise ProjectNotOwnedError(project_id)
        if project.banner_file_asset_id is None:
            raise ProjectBannerUnavailableError("This project has no banner")
        asset = self._repo.get_file_asset(project.banner_file_asset_id)
        if (
            asset is None
            or asset.kind != UploadKind.PROJECT_BANNER
            or asset.status != UploadStatus.READY
        ):
            raise ProjectBannerUnavailableError("The banner source is unavailable")
        banner = self._read_with_source(project, asset)
        if banner is None:
            raise RuntimeError("Project banner could not be read")
        return banner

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
            project.banner_crop_x = None
            project.banner_crop_y = None
            project.banner_crop_width = None
            project.banner_crop_height = None
            self._repo.update(project)
            if asset is not None:
                locations = self._upload_service.delete_asset(asset)
        return locations

    def _read_with_source(
        self, project: Project, asset: FileAsset
    ) -> ProjectBannerRead | None:
        bucket = UPLOAD_KINDS[UploadKind.PROJECT_BANNER].bucket
        source_url = self._storage.presign_view(bucket, asset.storage_key)
        return project_banner_read(project, asset, source_url)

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
