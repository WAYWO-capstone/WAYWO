# AI declaration: 50% or more AI-generated
import uuid
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.core.models_registry  # noqa: F401  pylint: disable=unused-import
from app.accounts.users.models import User
from app.core.base import Base
from app.media.enums import UploadKind, UploadStatus
from app.media.exceptions import MediaAttachmentUnavailableError
from app.media.kinds import PROJECT_BANNER_VARIANT, UPLOAD_KINDS, variant_key
from app.media.models import FileAsset
from app.media.repository import FileAssetRepository
from app.media.service import StoredObjectLocation, UploadService
from app.projects.project.banner_service import (
    ProjectBannerService,
    project_banner_read,
)
from app.projects.project.enums import ProjectStatus
from app.projects.project.exceptions import ProjectNotOwnedError
from app.projects.project.models import Category, Project
from app.projects.project.repository import ProjectRepository
from app.projects.project.schemas import ProjectBannerUpdate
from app.projects.project.service import ProjectService


class FakeStorage:
    def __init__(self) -> None:
        self.deleted: list[tuple[str, str]] = []

    def delete_object(self, bucket: str, key: str) -> None:
        self.deleted.append((bucket, key))

    def presign_get(
        self,
        bucket: str,
        key: str,
        filename: str,
        *,
        inline: bool = False,
        content_type: str | None = None,
    ) -> str:
        return (
            f"https://r2.example/{bucket}/{key}"
            f"?inline={inline}&type={content_type}&file={filename}&signature=fake"
        )


@pytest.fixture
def sessions() -> Iterator[sessionmaker]:
    engine: Engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(
        engine,
        "connect",
        lambda connection, _: connection.execute("PRAGMA foreign_keys=ON"),
    )
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, expire_on_commit=False)
    engine.dispose()


def seed_banner(sessions: sessionmaker):
    owner = User(id=uuid.uuid4(), username="banner-owner", email="banner@example.com")
    category = Category(name="banner-category", description="")
    asset = FileAsset(
        id=uuid.uuid4(),
        owner_id=owner.id,
        kind=UploadKind.PROJECT_BANNER,
        filename="banner.jpg",
        mime_type="image/jpeg",
        size_bytes=1,
        storage_key=f"project-banners/{owner.id}/original",
        status=UploadStatus.READY,
        attached=True,
    )
    project = Project(
        id=uuid.uuid4(),
        author_id=owner.id,
        title="Banner project",
        summary="Project summary",
        description="",
        status=ProjectStatus.DRAFT,
        public=False,
        category=category,
        banner_file_asset_id=asset.id,
    )
    with sessions.begin() as session:
        session.add_all([owner, category, asset, project])
    bucket = UPLOAD_KINDS[UploadKind.PROJECT_BANNER].bucket
    return owner, project, asset, bucket


def test_attaching_and_replacing_banner_uses_private_presigned_url_and_cleans_old_asset(
    sessions: sessionmaker,
):
    storage = FakeStorage()
    owner, project, previous, bucket = seed_banner(sessions)
    replacement = FileAsset(
        id=uuid.uuid4(),
        owner_id=owner.id,
        kind=UploadKind.PROJECT_BANNER,
        filename="new-banner.webp",
        mime_type="image/webp",
        size_bytes=1,
        storage_key=f"project-banners/{owner.id}/replacement",
        status=UploadStatus.READY,
    )
    with sessions.begin() as session:
        session.add(replacement)

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        banner, cleanup = service.update(
            project.id,
            owner.id,
            ProjectBannerUpdate(upload_id=replacement.id),
        )

    with sessions() as session:
        saved = session.get(Project, project.id)
        assert saved is not None
        assert saved.banner_file_asset_id == replacement.id
        assert session.get(FileAsset, previous.id) is None
        attached = session.get(FileAsset, replacement.id)
        assert attached is not None and attached.attached
        read = project_banner_read(saved, attached, storage)
        assert read is not None
        assert read.image_url == banner.image_url

    expected_key = variant_key(replacement.storage_key, PROJECT_BANNER_VARIANT)
    assert f"{bucket}/{expected_key}" in banner.image_url
    assert "inline=True" in banner.image_url
    assert "type=image/webp" in banner.image_url
    assert cleanup == [
        StoredObjectLocation(bucket, previous.storage_key),
        StoredObjectLocation(
            bucket, variant_key(previous.storage_key, PROJECT_BANNER_VARIANT)
        ),
    ]


def test_removing_banner_clears_project_and_releases_private_asset(
    sessions: sessionmaker,
):
    storage = FakeStorage()
    owner, project, asset, bucket = seed_banner(sessions)
    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        locations = service.remove(project.id, owner.id)

    with sessions() as session:
        saved = session.get(Project, project.id)
        assert saved is not None
        assert saved.banner_file_asset_id is None
        assert session.get(FileAsset, asset.id) is None

    assert locations == [
        StoredObjectLocation(bucket, asset.storage_key),
        StoredObjectLocation(
            bucket, variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)
        ),
    ]

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        assert service.remove(project.id, owner.id) == []


def test_deleting_project_releases_banner_asset(sessions: sessionmaker):
    storage = FakeStorage()
    owner, project, asset, bucket = seed_banner(sessions)
    with sessions.begin() as session:
        upload_service = UploadService(FileAssetRepository(session), storage)
        service = ProjectService(ProjectRepository(session))
        locations = service.delete_project(project.id, owner.id, upload_service)

    with sessions() as session:
        assert session.get(Project, project.id) is None
        assert session.get(FileAsset, asset.id) is None
    assert locations == [
        StoredObjectLocation(bucket, asset.storage_key),
        StoredObjectLocation(
            bucket, variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)
        ),
    ]


def test_non_owner_cannot_update_or_remove_banner(sessions: sessionmaker):
    storage = FakeStorage()
    owner, project, _, _ = seed_banner(sessions)
    other_upload = FileAsset(
        id=uuid.uuid4(),
        owner_id=owner.id,
        kind=UploadKind.PROJECT_BANNER,
        filename="banner.webp",
        mime_type="image/webp",
        size_bytes=1,
        storage_key=f"project-banners/{owner.id}/other",
        status=UploadStatus.READY,
    )
    with sessions.begin() as session:
        session.add(other_upload)

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        with pytest.raises(ProjectNotOwnedError):
            service.update(
                project.id,
                uuid.uuid4(),
                ProjectBannerUpdate(upload_id=other_upload.id),
            )
        with pytest.raises(ProjectNotOwnedError):
            service.remove(project.id, uuid.uuid4())


def test_unready_upload_cannot_be_attached_as_banner(sessions: sessionmaker):
    storage = FakeStorage()
    owner, project, _, _ = seed_banner(sessions)
    processing = FileAsset(
        id=uuid.uuid4(),
        owner_id=owner.id,
        kind=UploadKind.PROJECT_BANNER,
        filename="banner.webp",
        mime_type="image/webp",
        size_bytes=1,
        storage_key=f"project-banners/{owner.id}/processing",
        status=UploadStatus.PROCESSING,
    )
    with sessions.begin() as session:
        session.add(processing)

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        with pytest.raises(MediaAttachmentUnavailableError):
            service.update(
                project.id,
                owner.id,
                ProjectBannerUpdate(upload_id=processing.id),
            )
