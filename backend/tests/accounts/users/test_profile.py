# AI declaration: 50% or more AI-generated
import uuid
from collections.abc import Iterator
from io import BytesIO

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy.orm import Session

from app.accounts.users.service import MAX_PROFILE_PICTURE_BYTES
from app.core.database import SessionLocal, get_session
from app.main import app
from app.media.dependencies import get_object_storage
from app.media.service import profile_picture_url
from app.social.router import get_public_profile


@pytest.fixture
def client() -> Iterator[TestClient]:
    get_object_storage.cache_clear()
    session = SessionLocal()

    def override_get_session() -> Iterator[Session]:
        yield session

    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        session.rollback()
        session.close()
        app.dependency_overrides.clear()


def _account() -> dict[str, str]:
    suffix = uuid.uuid4().hex[:8]
    return {
        "username": f"user-{suffix}",
        "email": f"user-{suffix}@example.com",
        "password": "password123",
    }


def _block_r2(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "app.media.service.boto3.client",
        lambda *args, **kwargs: object(),
    )


def _register_and_login(client: TestClient) -> tuple[dict[str, str], str]:
    account = _account()
    client.post("/auth/register", json=account)
    login = client.post(
        "/auth/login",
        json={"login": account["email"], "password": account["password"]},
    )
    return account, login.json()["access_token"]


def test_get_my_profile_requires_a_token(client: TestClient) -> None:
    response = client.get("/users/me")

    assert response.status_code == 401


def test_get_my_profile_rejects_a_bad_token(client: TestClient) -> None:
    response = client.get("/users/me", headers={"Authorization": "Bearer not-a-token"})

    assert response.status_code == 401


def test_get_my_profile_returns_the_logged_in_user(client: TestClient) -> None:
    account, token = _register_and_login(client)

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json() == {
        "username": account["username"],
        "bio": None,
        "profile_picture_link": None,
        "email": account["email"],
    }


def test_update_my_profile_changes_only_the_sent_field(client: TestClient) -> None:
    account, token = _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    bio_response = client.patch(
        "/users/me",
        headers=headers,
        json={"bio": "Making a table"},
    )

    assert bio_response.status_code == 200
    assert bio_response.json() == {
        "username": account["username"],
        "bio": "Making a table",
        "profile_picture_link": None,
    }


def test_update_my_profile_rejects_a_picture_link(client: TestClient) -> None:
    _, token = _register_and_login(client)

    response = client.patch(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"profile_picture_link": "https://example.com/me.png"},
    )

    assert response.status_code == 422


def test_update_my_profile_rejects_account_fields(client: TestClient) -> None:
    _, token = _register_and_login(client)

    response = client.patch(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"username": "someone-else"},
    )

    assert response.status_code == 422


def test_public_profile_does_not_require_a_token(client: TestClient) -> None:
    account, token = _register_and_login(client)
    client.patch(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"bio": "Public bio"},
    )

    response = client.get(f"/users/{account['username']}")

    assert response.status_code == 200
    assert response.json()["username"] == account["username"]
    assert response.json()["bio"] == "Public bio"
    assert response.json()["followers_count"] == 0
    assert response.json()["following_count"] == 0
    assert "email" not in response.json()


def test_public_profile_includes_follow_counts(client: TestClient) -> None:
    follower, token = _register_and_login(client)
    creator = _account()
    client.post("/auth/register", json=creator)
    headers = {"Authorization": f"Bearer {token}"}

    follow_response = client.post(
        f"/follows/{creator['username']}",
        headers=headers,
    )

    assert follow_response.status_code == 201
    response = client.get(f"/users/{creator['username']}")

    assert response.status_code == 200
    assert response.json()["followers_count"] == 1
    assert response.json()["following_count"] == 0

    follower_profile = client.get(f"/users/{follower['username']}")
    assert follower_profile.json()["following_count"] == 1


def test_public_following_returns_followed_creators(client: TestClient) -> None:
    follower, token = _register_and_login(client)
    creator = _account()
    client.post("/auth/register", json=creator)
    headers = {"Authorization": f"Bearer {token}"}
    client.post(f"/follows/{creator['username']}", headers=headers)

    response = client.get(f"/users/{follower['username']}/following")

    assert response.status_code == 200
    assert [item["username"] for item in response.json()] == [creator["username"]]


def test_upload_profile_picture_saves_the_public_link(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    account, token = _register_and_login(client)
    _block_r2(monkeypatch)

    def fake_upload(
        _self, _user_id: uuid.UUID, _content: bytes, _content_type: str
    ) -> str:
        return "profile-pictures/me.png"

    monkeypatch.setattr(
        "app.accounts.users.router.ObjectStorage.upload_profile_picture",
        fake_upload,
    )

    response = client.post(
        "/users/me/picture",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("me.png", b"image-bytes", "image/png")},
    )
    public_response = client.get(f"/users/{account['username']}")

    expected = profile_picture_url("profile-pictures/me.png")
    assert response.status_code == 200
    assert response.json()["profile_picture_link"] == expected
    assert public_response.json()["profile_picture_link"] == expected


def test_upload_profile_picture_deletes_the_previous_picture(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, token = _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}
    _block_r2(monkeypatch)
    keys = iter(["profile-pictures/first.png", "profile-pictures/second.png"])
    deleted: list[str] = []
    monkeypatch.setattr(
        "app.accounts.users.router.ObjectStorage.upload_profile_picture",
        lambda self, user_id, content, content_type: next(keys),
    )
    monkeypatch.setattr(
        "app.accounts.users.router.ObjectStorage.delete_profile_picture",
        lambda self, key: deleted.append(key),
    )

    for _ in range(2):
        response = client.post(
            "/users/me/picture",
            headers=headers,
            files={"file": ("me.png", b"image-bytes", "image/png")},
        )

    assert response.json()["profile_picture_link"] == profile_picture_url(
        "profile-pictures/second.png"
    )
    assert deleted == ["profile-pictures/first.png"]


def test_upload_profile_picture_requires_a_token(client: TestClient) -> None:
    response = client.post(
        "/users/me/picture",
        files={"file": ("me.png", b"image-bytes", "image/png")},
    )

    assert response.status_code == 401


def test_upload_profile_picture_rejects_a_non_image(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, token = _register_and_login(client)
    _block_r2(monkeypatch)

    response = client.post(
        "/users/me/picture",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Profile picture must be a JPEG, PNG, or WebP image"
    )


def test_upload_profile_picture_rejects_bytes_that_are_not_an_image(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, token = _register_and_login(client)
    _block_r2(monkeypatch)

    response = client.post(
        "/users/me/picture",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("me.png", b"not-a-real-image", "image/png")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Profile picture must be a JPEG, PNG, or WebP image"
    )


def test_upload_profile_picture_accepts_a_real_png(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    account, token = _register_and_login(client)

    class StoredObject:
        def put_object(self, **_kwargs: object) -> None:
            return None

        def delete_object(self, **_kwargs: object) -> None:
            return None

    monkeypatch.setattr(
        "app.media.service.boto3.client",
        lambda *args, **kwargs: StoredObject(),
    )
    picture = BytesIO()
    Image.new("RGB", (1, 1)).save(picture, format="PNG")

    response = client.post(
        "/users/me/picture",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("me.png", picture.getvalue(), "image/png")},
    )
    public_response = client.get(f"/users/{account['username']}")

    link = response.json()["profile_picture_link"]
    assert response.status_code == 200
    assert link.startswith(profile_picture_url("profile-pictures/"))
    assert "?" not in link
    assert (
        public_response.json()["profile_picture_link"]
        == response.json()["profile_picture_link"]
    )


def test_upload_profile_picture_rejects_a_file_over_5_mb(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, token = _register_and_login(client)
    _block_r2(monkeypatch)

    response = client.post(
        "/users/me/picture",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "me.png",
                b"x" * (MAX_PROFILE_PICTURE_BYTES + 1),
                "image/png",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Profile picture must be 5 MB or smaller"


def test_delete_profile_picture_clears_the_link(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    account, token = _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}
    client.patch(
        "/users/me",
        headers=headers,
        json={"bio": "Making a table"},
    )
    _block_r2(monkeypatch)
    monkeypatch.setattr(
        "app.accounts.users.router.ObjectStorage.upload_profile_picture",
        lambda self, user_id, content, content_type: "profile-pictures/me.png",
    )
    client.post(
        "/users/me/picture",
        headers=headers,
        files={"file": ("me.png", b"image-bytes", "image/png")},
    )
    deleted: list[str] = []
    monkeypatch.setattr(
        "app.accounts.users.router.ObjectStorage.delete_profile_picture",
        lambda self, key: deleted.append(key),
    )

    response = client.delete("/users/me/picture", headers=headers)
    public_response = client.get(f"/users/{account['username']}")

    assert response.status_code == 204
    assert response.content == b""
    assert public_response.json()["profile_picture_link"] is None
    assert public_response.json()["bio"] == "Making a table"
    assert deleted == ["profile-pictures/me.png"]


def test_delete_profile_picture_requires_a_token(client: TestClient) -> None:
    response = client.delete("/users/me/picture")

    assert response.status_code == 401


def test_delete_profile_picture_returns_404_when_missing(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, token = _register_and_login(client)
    _block_r2(monkeypatch)

    response = client.delete(
        "/users/me/picture",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "You do not have a profile picture"


def test_public_profile_rejects_a_slash_in_the_username() -> None:
    session = SessionLocal()
    try:
        with pytest.raises(HTTPException) as exc:
            get_public_profile("ada/lovelace", session)
    finally:
        session.close()

    assert exc.value.status_code == 400
    assert exc.value.detail == "Username cannot contain '/'"


def test_public_profile_returns_404_for_an_unknown_user(client: TestClient) -> None:
    response = client.get("/users/missing-user")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
