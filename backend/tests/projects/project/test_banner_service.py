import uuid
from collections.abc import Iterator
from io import BytesIO
from typing import BinaryIO

import pytest
from PIL import Image
from pydantic import ValidationError
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.core.models_registry  # noqa: F401  pylint: disable=unused-import
from app.accounts.users.models import User
from app.core.base import Base
from app.media.enums import UploadKind, UploadStatus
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
from app.projects.project.schemas import ProjectBannerCrop, ProjectBannerUpdate
from app.projects.project.service import ProjectService


class FakeStorage:
    def __init__(self) -> None:
        self.contents: dict[str, bytes] = {}
        self.content_types: dict[str, str] = {}

    def download_to(self, bucket: str, key: str, destination: BinaryIO) -> None:
        destination.write(self.contents[f"{bucket}/{key}"])

    def put_object(self, bucket: str, key: str, body: bytes, content_type: str) -> None:
        location = f"{bucket}/{key}"
        self.contents[location] = body
        self.content_types[location] = content_type

    def delete_object(self, bucket: str, key: str) -> None:
        self.contents.pop(f"{bucket}/{key}", None)

    def presign_view(self, bucket: str, key: str) -> str:
        return f"https://r2.example/{bucket}/{key}?signature=fake"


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


def source_image(color: tuple[int, int, int]) -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (200, 100), color).save(buffer, "JPEG")
    return buffer.getvalue()


def seed_banner(sessions: sessionmaker, storage: FakeStorage):
    owner = User(id=uuid.uuid4(), username="banner-owner", email="banner@example.com")
    category = Category(name="banner-category", description="")
    asset_id = uuid.uuid4()
    asset = FileAsset(
        id=asset_id,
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
        banner_crop_x=0,
        banner_crop_y=0,
        banner_crop_width=100,
        banner_crop_height=100,
    )
    with sessions.begin() as session:
        session.add_all([owner, category, asset, project])
    bucket = UPLOAD_KINDS[UploadKind.PROJECT_BANNER].bucket
    storage.contents[f"{bucket}/{asset.storage_key}"] = source_image((255, 0, 0))
    storage.contents[
        f"{bucket}/{variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)}"
    ] = b"old crop"
    return owner, project, asset, bucket


def test_recropping_keeps_original_source_and_updates_saved_area(
    sessions: sessionmaker,
):
    storage = FakeStorage()
    owner, project, asset, bucket = seed_banner(sessions, storage)
    source_key = f"{bucket}/{asset.storage_key}"
    original = storage.contents[source_key]

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        banner, cleanup = service.update(
            project.id,
            owner.id,
            ProjectBannerUpdate(
                crop_area=ProjectBannerCrop(x=25, y=0, width=50, height=100)
            ),
        )

    with sessions() as session:
        saved = session.get(Project, project.id)
        assert saved is not None
        assert saved.banner_file_asset_id == asset.id
        assert saved.banner_crop_x == 25
        assert saved.banner_crop_width == 50
        public_read = project_banner_read(saved, asset)
        assert public_read is not None
        assert public_read.source_url is None
    assert storage.contents[source_key] == original
    assert banner.source_url is not None and asset.storage_key in banner.source_url
    assert banner.crop_area.x == 25
    assert not cleanup
    public_key = (
        f"{UPLOAD_KINDS[UploadKind.PICTURE].bucket}/"
        f"{variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)}"
    )
    assert public_key in storage.contents
    assert storage.content_types[public_key] == "image/webp"
    assert (
        f"{UPLOAD_KINDS[UploadKind.PICTURE].bucket}/{asset.storage_key}"
        not in storage.contents
    )


def test_replacing_banner_releases_previous_asset_for_storage_cleanup(
    sessions: sessionmaker,
):
    storage = FakeStorage()
    owner, project, previous, bucket = seed_banner(sessions, storage)
    replacement = FileAsset(
        id=uuid.uuid4(),
        owner_id=owner.id,
        kind=UploadKind.PROJECT_BANNER,
        filename="new-banner.jpg",
        mime_type="image/jpeg",
        size_bytes=1,
        storage_key=f"project-banners/{owner.id}/replacement",
        status=UploadStatus.READY,
    )
    with sessions.begin() as session:
        session.add(replacement)
    storage.contents[f"{bucket}/{replacement.storage_key}"] = source_image((0, 0, 255))

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        banner, cleanup = service.update(
            project.id,
            owner.id,
            ProjectBannerUpdate(
                upload_id=replacement.id,
                crop_area=ProjectBannerCrop(x=0, y=0, width=100, height=100),
            ),
        )

    with sessions() as session:
        saved = session.get(Project, project.id)
        assert saved is not None
        assert saved.banner_file_asset_id == replacement.id
        assert session.get(FileAsset, previous.id) is None
        attached = session.get(FileAsset, replacement.id)
        assert attached is not None and attached.attached
    assert (
        banner.source_url is not None and replacement.storage_key in banner.source_url
    )
    assert StoredObjectLocation(bucket, previous.storage_key) in cleanup
    assert (
        StoredObjectLocation(
            bucket, variant_key(previous.storage_key, PROJECT_BANNER_VARIANT)
        )
        in cleanup
    )
    assert (
        StoredObjectLocation(
            UPLOAD_KINDS[UploadKind.PICTURE].bucket,
            variant_key(previous.storage_key, PROJECT_BANNER_VARIANT),
        )
        in cleanup
    )


def test_removing_banner_clears_project_and_releases_source_and_variants(
    sessions: sessionmaker,
):
    storage = FakeStorage()
    owner, project, asset, bucket = seed_banner(sessions, storage)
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
        assert saved.banner_crop_x is None
        assert saved.banner_crop_y is None
        assert saved.banner_crop_width is None
        assert saved.banner_crop_height is None
        assert session.get(FileAsset, asset.id) is None

    assert StoredObjectLocation(bucket, asset.storage_key) in locations
    assert (
        StoredObjectLocation(
            bucket, variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)
        )
        in locations
    )
    assert (
        StoredObjectLocation(
            UPLOAD_KINDS[UploadKind.PICTURE].bucket,
            variant_key(asset.storage_key, PROJECT_BANNER_VARIANT),
        )
        in locations
    )

    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        assert service.remove(project.id, owner.id) == []


def test_deleting_project_releases_banner_source_and_variants(sessions: sessionmaker):
    storage = FakeStorage()
    owner, project, asset, bucket = seed_banner(sessions, storage)
    with sessions.begin() as session:
        upload_service = UploadService(FileAssetRepository(session), storage)
        service = ProjectService(ProjectRepository(session))
        locations = service.delete_project(project.id, owner.id, upload_service)

    with sessions() as session:
        assert session.get(Project, project.id) is None
        assert session.get(FileAsset, asset.id) is None
    assert StoredObjectLocation(bucket, asset.storage_key) in locations
    assert (
        StoredObjectLocation(
            bucket, variant_key(asset.storage_key, PROJECT_BANNER_VARIANT)
        )
        in locations
    )
    assert (
        StoredObjectLocation(
            UPLOAD_KINDS[UploadKind.PICTURE].bucket,
            variant_key(asset.storage_key, PROJECT_BANNER_VARIANT),
        )
        in locations
    )


def test_only_owner_can_request_private_banner_source(
    sessions: sessionmaker,
):
    storage = FakeStorage()
    owner, project, _, _ = seed_banner(sessions, storage)
    with sessions.begin() as session:
        service = ProjectBannerService(
            ProjectRepository(session),
            UploadService(FileAssetRepository(session), storage),
            storage,
        )
        banner = service.get_for_owner(project.id, owner.id)
        with pytest.raises(ProjectNotOwnedError):
            service.get_for_owner(project.id, uuid.uuid4())
        with pytest.raises(ProjectNotOwnedError):
            service.remove(project.id, uuid.uuid4())

    assert banner.source_url is not None
    assert "signature=fake" in banner.source_url


@pytest.mark.parametrize(
    "crop",
    [
        {"x": 90, "y": 0, "width": 20, "height": 100},
        {"x": 0, "y": 90, "width": 100, "height": 20},
        {"x": 0, "y": 0, "width": 0, "height": 100},
    ],
)
def test_crop_area_must_be_inside_source_image(crop: dict[str, int]):
    with pytest.raises(ValidationError):
        ProjectBannerCrop(**crop)
