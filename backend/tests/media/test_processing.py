# AI declaration: Below 50% AI-generated
import uuid
from collections.abc import Iterator
from datetime import timedelta
from io import BytesIO
from typing import Any, BinaryIO

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Registers every model so foreign keys to users resolve in create_all.
import app.core.models_registry  # noqa: F401  pylint: disable=unused-import
from app.accounts.users.models import User
from app.core.base import Base
from app.core.common import utcnow
from app.core.database import get_session
from app.media.dependencies import get_upload_processor
from app.media.enums import UploadKind, UploadStatus
from app.media.models import FileAsset
from app.media.processing import (
    INTERRUPTED_AFTER,
    UploadProcessor,
    fail_interrupted_processing,
)
from app.media.router import router as media_router
from app.media.dependencies import get_object_storage
from app.media.service import StoredObject
from app.projects.project.dependencies import get_current_user_id


class FakeStorage:
    """Stands in for R2, keeping each object's bytes."""

    def __init__(self) -> None:
        self.contents: dict[str, tuple[bytes, str]] = {}
        self.deleted: list[str] = []
        self.signed: list[dict[str, str]] = []

    def presign_put(self, bucket: str, key: str, content_type: str) -> str:
        self.signed.append({"bucket": bucket, "key": key, "content_type": content_type})
        return f"https://r2.example/{bucket}/{key}?signature=fake"

    def head_object(self, bucket: str, key: str) -> StoredObject | None:
        stored = self.contents.get(f"{bucket}/{key}")
        if stored is None:
            return None
        return StoredObject(size=len(stored[0]), content_type=stored[1])

    def download_to(self, bucket: str, key: str, destination: BinaryIO) -> None:
        destination.write(self.contents[f"{bucket}/{key}"][0])

    def put_object(self, bucket: str, key: str, body: bytes, content_type: str) -> None:
        self.contents[f"{bucket}/{key}"] = (body, content_type)

    def delete_object(self, bucket: str, key: str) -> None:
        self.deleted.append(f"{bucket}/{key}")
        self.contents.pop(f"{bucket}/{key}", None)


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(
        engine,
        "connect",
        lambda dbapi_connection, _: dbapi_connection.execute("PRAGMA foreign_keys=ON"),
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def sessions(engine: Engine) -> sessionmaker:
    return sessionmaker(bind=engine, expire_on_commit=False)


@pytest.fixture
def storage() -> FakeStorage:
    return FakeStorage()


@pytest.fixture
def owner(sessions: sessionmaker) -> User:
    user = User(id=uuid.uuid4(), username="owner", email="owner@example.com")
    with sessions.begin() as session:
        session.add(user)
    return user


@pytest.fixture
def client(
    sessions: sessionmaker, storage: FakeStorage, owner: User
) -> Iterator[TestClient]:
    app = FastAPI()
    app.include_router(media_router)

    def override_get_session() -> Iterator[Session]:
        with sessions() as session:
            try:
                yield session
                session.commit()
            except Exception:
                session.rollback()
                raise

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_object_storage] = lambda: storage
    app.dependency_overrides[get_upload_processor] = lambda: UploadProcessor(
        sessions, storage
    )
    app.dependency_overrides[get_current_user_id] = lambda: owner.id
    # TestClient runs background tasks before returning the response.
    with TestClient(app) as test_client:
        yield test_client


def jpeg_bytes(width: int = 2400, height: int = 1800) -> bytes:
    buffer = BytesIO()
    Image.linear_gradient("L").resize((width, height)).convert("RGB").save(
        buffer, "JPEG"
    )
    return buffer.getvalue()


def upload(
    client: TestClient, storage: FakeStorage, content: bytes, **changes: str
) -> dict[str, Any]:
    """Create an upload and do what the browser's PUT to R2 would."""
    payload = {
        "kind": "UPDATE_MEDIA",
        "filename": "frame.jpg",
        "mime_type": "image/jpeg",
    } | changes
    created = client.post(
        "/uploads", json=payload | {"size": len(content)}
    ).json()
    signed = storage.signed[-1]
    storage.put_object(signed["bucket"], signed["key"], content, signed["content_type"])
    return created | {"location": f"{signed['bucket']}/{signed['key']}"}


def complete(client: TestClient, upload_id: str):
    return client.post(f"/uploads/{upload_id}/complete")


def asset_in(sessions: sessionmaker, upload_id: str) -> FileAsset:
    with sessions() as session:
        asset = session.get(FileAsset, uuid.UUID(upload_id))
        assert asset is not None
        return asset


def test_update_image_is_processed_in_the_background(
    client: TestClient, storage: FakeStorage, sessions: sessionmaker
):
    created = upload(client, storage, jpeg_bytes())

    response = complete(client, created["upload_id"])

    # The request returns before processing; the job ran once it was sent.
    assert response.status_code == 200
    assert response.json()["status"] == "PROCESSING"
    assert client.get(f"/uploads/{created['upload_id']}").json()["status"] == "READY"
    original = created["location"]
    assert set(storage.contents) == {
        f"{original}.thumb.webp",
        f"{original}.display.webp",
    }
    assert all(kind == "image/webp" for _, kind in storage.contents.values())
    # The original is deleted: it still has its EXIF metadata.
    assert storage.deleted == [original]
    asset = asset_in(sessions, created["upload_id"])
    assert asset.uploaded_at is not None


def test_update_media_that_is_not_an_image_is_ready_at_once(
    client: TestClient, storage: FakeStorage
):
    created = upload(
        client, storage, b"%PDF-1.7", filename="notes.pdf", mime_type="application/pdf"
    )

    response = complete(client, created["upload_id"])

    assert response.json()["status"] == "READY"
    assert set(storage.contents) == {created["location"]}


def test_resource_images_are_kept_as_uploaded(client: TestClient, storage: FakeStorage):
    created = upload(client, storage, jpeg_bytes(), kind="RESOURCE")

    response = complete(client, created["upload_id"])

    assert response.json()["status"] == "READY"
    assert set(storage.contents) == {created["location"]}
    assert not storage.deleted


def test_project_banner_processing_creates_webp_and_deletes_original(
    client: TestClient, storage: FakeStorage
):
    created = upload(client, storage, jpeg_bytes(), kind="PROJECT_BANNER")

    response = complete(client, created["upload_id"])

    assert response.json()["status"] == "PROCESSING"
    assert client.get(f"/uploads/{created['upload_id']}").json()["status"] == "READY"
    assert set(storage.contents) == {f"{created['location']}.banner.webp"}
    assert storage.deleted == [created["location"]]


def test_repeating_complete_does_not_process_again(
    client: TestClient, storage: FakeStorage, sessions: sessionmaker
):
    created = upload(client, storage, jpeg_bytes())
    complete(client, created["upload_id"])
    deleted_after_first = list(storage.deleted)

    response = complete(client, created["upload_id"])

    assert response.json()["status"] == "READY"
    assert storage.deleted == deleted_after_first
    assert asset_in(sessions, created["upload_id"]).status == UploadStatus.READY


def test_image_that_cannot_be_processed_fails_and_is_deleted(
    client: TestClient, storage: FakeStorage
):
    # Passes the size and type checks, but isn't a JPEG.
    created = upload(client, storage, b"not really a jpeg")

    response = complete(client, created["upload_id"])

    assert response.json()["status"] == "PROCESSING"
    assert client.get(f"/uploads/{created['upload_id']}").json()["status"] == "FAILED"
    assert not storage.contents
    assert created["location"] in storage.deleted


def test_storage_error_fails_the_upload_and_removes_stored_variants(
    client: TestClient, storage: FakeStorage
):
    created = upload(client, storage, jpeg_bytes())
    real_put = storage.put_object
    puts: list[str] = []

    def put_then_fail(bucket: str, key: str, body: bytes, content_type: str) -> None:
        puts.append(key)
        if len(puts) == 2:
            raise OSError("R2 is unavailable")
        real_put(bucket, key, body, content_type)

    storage.put_object = put_then_fail  # type: ignore[method-assign]

    complete(client, created["upload_id"])

    assert client.get(f"/uploads/{created['upload_id']}").json()["status"] == "FAILED"
    assert not storage.contents
    assert f"{created['location']}.thumb.webp" in storage.deleted


def test_job_does_nothing_unless_the_upload_is_processing(
    sessions: sessionmaker, storage: FakeStorage, owner: User
):
    with sessions.begin() as session:
        asset = FileAsset(
            owner_id=owner.id,
            kind=UploadKind.UPDATE_MEDIA,
            filename="frame.jpg",
            mime_type="image/jpeg",
            size_bytes=10,
            storage_key="update-media/key",
            status=UploadStatus.READY,
        )
        session.add(asset)

    UploadProcessor(sessions, storage).process(asset.id)
    UploadProcessor(sessions, storage).process(uuid.uuid4())

    assert not storage.deleted
    assert asset_in(sessions, str(asset.id)).status == UploadStatus.READY


def test_upload_deleted_during_processing_leaves_no_files(
    client: TestClient, storage: FakeStorage, sessions: sessionmaker
):
    created = upload(client, storage, jpeg_bytes())
    real_put = storage.put_object

    def delete_asset_then_put(bucket: str, key: str, body: bytes, content_type: str) -> None:
        with sessions.begin() as session:
            asset = session.get(FileAsset, uuid.UUID(created["upload_id"]))
            if asset is not None:
                session.delete(asset)
        real_put(bucket, key, body, content_type)

    storage.put_object = delete_asset_then_put  # type: ignore[method-assign]

    complete(client, created["upload_id"])

    assert not storage.contents


def test_startup_check_does_not_create_storage_when_nothing_was_interrupted(
    sessions: sessionmaker,
):
    def no_storage() -> FakeStorage:
        raise AssertionError("the R2 client was created")

    assert fail_interrupted_processing(sessions, no_storage) == 0


def test_uploads_interrupted_by_a_restart_are_failed(
    sessions: sessionmaker, storage: FakeStorage, owner: User
):
    now = utcnow()

    def processing_asset(verified_ago: timedelta) -> FileAsset:
        return FileAsset(
            owner_id=owner.id,
            kind=UploadKind.UPDATE_MEDIA,
            filename="frame.jpg",
            mime_type="image/jpeg",
            size_bytes=10,
            storage_key=f"update-media/{uuid.uuid4()}",
            status=UploadStatus.PROCESSING,
            uploaded_at=now - verified_ago,
        )

    interrupted = processing_asset(INTERRUPTED_AFTER + timedelta(minutes=1))
    # Maybe still being processed by the previous instance during a deploy.
    recent = processing_asset(timedelta(seconds=30))
    with sessions.begin() as session:
        session.add_all([interrupted, recent])

    failed = fail_interrupted_processing(sessions, lambda: storage, now=now)

    assert failed == 1
    assert asset_in(sessions, str(interrupted.id)).status == UploadStatus.FAILED
    assert asset_in(sessions, str(recent.id)).status == UploadStatus.PROCESSING
    bucket = storage.deleted[0].split("/", 1)[0]
    assert storage.deleted == [
        f"{bucket}/{interrupted.storage_key}",
        f"{bucket}/{interrupted.storage_key}.thumb.webp",
        f"{bucket}/{interrupted.storage_key}.display.webp",
    ]
