# AI declaration: 50% or more AI-generated
from io import BytesIO
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.media import local_storage
from app.media.dependencies import get_object_storage
from app.media.local_storage import InvalidStoragePathError, LocalObjectStorage
from app.media.local_storage_router import get_local_storage, router
from app.media.service import profile_picture_url

PRIVATE = "private-bucket"
PUBLIC = settings.r2_bucket_name
KEY = "resources/owner/file-id"


@pytest.fixture
def storage(tmp_path: Path) -> LocalObjectStorage:
    return LocalObjectStorage(tmp_path, base_url="/local-storage", secret="test-secret")


@pytest.fixture
def client(storage: LocalObjectStorage) -> TestClient:
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_local_storage] = lambda: storage
    return TestClient(app)


def _put(client: TestClient, url: str, body: bytes, content_type: str, **headers: str):
    return client.put(
        url,
        content=body,
        headers={"Content-Type": content_type, "If-None-Match": "*", **headers},
    )


def test_signed_upload_then_signed_download(
    client: TestClient, storage: LocalObjectStorage
) -> None:
    url = storage.presign_put(PRIVATE, KEY, "application/pdf")
    upload = _put(client, url, b"%PDF", "application/pdf")

    assert upload.status_code == 200
    stored = storage.head_object(PRIVATE, KEY)
    assert stored is not None
    assert (stored.size, stored.content_type) == (4, "application/pdf")

    download = client.get(
        storage.presign_get(PRIVATE, KEY, "plan v2.pdf", content_type="application/pdf")
    )
    assert download.status_code == 200
    assert download.content == b"%PDF"
    assert download.headers["content-type"].startswith("application/pdf")
    assert download.headers["content-disposition"] == "attachment; filename*=UTF-8''plan%20v2.pdf"


def test_upload_link_works_only_once(
    client: TestClient, storage: LocalObjectStorage
) -> None:
    url = storage.presign_put(PRIVATE, KEY, "text/plain")

    assert _put(client, url, b"first", "text/plain").status_code == 200
    assert _put(client, url, b"second", "text/plain").status_code == 412
    assert storage.object_path(PRIVATE, KEY).read_bytes() == b"first"


@pytest.mark.parametrize(
    ("content_type", "headers"),
    [
        ("image/png", {}),
        ("text/plain", {"If-None-Match": ""}),
    ],
    ids=["other content type", "no If-None-Match"],
)
def test_upload_must_match_what_was_signed(
    client: TestClient,
    storage: LocalObjectStorage,
    content_type: str,
    headers: dict[str, str],
) -> None:
    url = storage.presign_put(PRIVATE, KEY, "text/plain")

    response = _put(client, url, b"data", content_type, **headers)

    assert response.status_code == 403
    assert storage.head_object(PRIVATE, KEY) is None


def test_tampered_or_expired_links_are_rejected(
    client: TestClient, storage: LocalObjectStorage, monkeypatch: pytest.MonkeyPatch
) -> None:
    url = storage.presign_put(PRIVATE, KEY, "text/plain")
    other_key = url.replace(KEY, "resources/owner/other")
    assert _put(client, other_key, b"x", "text/plain").status_code == 403

    real_time = local_storage.time.time
    monkeypatch.setattr(local_storage.time, "time", lambda: real_time() + 3600)
    assert _put(client, url, b"x", "text/plain").status_code == 403


def test_private_files_need_a_signed_link(
    client: TestClient, storage: LocalObjectStorage
) -> None:
    storage.put_object(PRIVATE, KEY, b"secret", "text/plain")

    assert client.get(f"/local-storage/{PRIVATE}/{KEY}").status_code == 403
    signed = storage.presign_get(PRIVATE, KEY, "notes.txt", inline=True)
    assert client.get(signed.replace("inline", "attachment")).status_code == 403


def test_public_files_are_served_without_a_signature(
    client: TestClient, storage: LocalObjectStorage
) -> None:
    storage.put_object(PUBLIC, "profile-pictures/user/me.png", b"png", "image/png")

    response = client.get(f"/local-storage/{PUBLIC}/profile-pictures/user/me.png")

    assert response.status_code == 200
    assert response.content == b"png"
    assert response.headers["content-type"] == "image/png"
    assert client.get(f"/local-storage/{PUBLIC}/missing.png").status_code == 404


@pytest.mark.parametrize(
    ("bucket", "key"),
    [("..", "x"), ("bucket", "../../outside"), ("bucket", ""), ("bucket", "/etc/passwd")],
)
def test_paths_cannot_leave_the_storage_folder(
    storage: LocalObjectStorage, bucket: str, key: str
) -> None:
    with pytest.raises(InvalidStoragePathError):
        storage.object_path(bucket, key)


def test_traversal_through_the_route_is_not_found(client: TestClient) -> None:
    response = client.get(f"/local-storage/{PUBLIC}/..%2F..%2F..%2Fetc%2Fpasswd")

    assert response.status_code == 404


def test_objects_round_trip_for_image_processing(storage: LocalObjectStorage) -> None:
    storage.put_object(PRIVATE, KEY, b"original", "image/png")
    download = BytesIO()

    storage.download_to(PRIVATE, KEY, download)
    storage.delete_object(PRIVATE, KEY)
    storage.delete_object(PRIVATE, KEY)

    assert download.getvalue() == b"original"
    assert storage.head_object(PRIVATE, KEY) is None


def test_local_backend_is_chosen_by_setting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "storage_backend", "local")
    get_object_storage.cache_clear()
    try:
        assert isinstance(get_object_storage(), LocalObjectStorage)
        assert profile_picture_url("profile-pictures/u/p.png") == (
            f"{settings.local_storage_base_url}/{PUBLIC}/profile-pictures/u/p.png"
        )
    finally:
        get_object_storage.cache_clear()
