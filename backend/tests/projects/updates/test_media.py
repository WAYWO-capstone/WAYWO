# AI declaration: 50% or more AI-generated
import uuid
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, object_session

from app.accounts.users.models import User
from app.media.enums import UploadKind, UploadStatus
from app.media.kinds import UPLOAD_KINDS
from app.media.models import FileAsset
from app.media.service import ObjectStorage, SIGNED_URL_TTL
from app.projects.project.dependencies import (
    get_current_user_id,
    get_optional_current_user_id,
)
from app.projects.project.models import Project
from app.projects.updates.media.models import UpdateMedia
from app.projects.updates.models import Update


def attach_media(
    client: TestClient,
    project: Project,
    update: dict,
    upload_id: uuid.UUID,
):
    return client.post(
        f"/projects/{project.id}/updates/{update['id']}/media",
        json={"upload_id": str(upload_id)},
    )


def test_create_update_with_media_upload_ids(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    asset = make_owned_asset(filename="first.pdf")

    response = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    )

    assert response.status_code == 201
    body = response.json()
    assert len(body["media"]) == 1
    assert body["media"][0]["filename"] == "first.pdf"

    with Session(engine) as session:
        saved_asset = session.get(FileAsset, asset.id)
        media_row = session.scalar(select(UpdateMedia))
        saved_update = session.get(Update, uuid.UUID(body["id"]))

    assert saved_asset is not None
    assert saved_asset.attached is True
    assert media_row is not None
    assert saved_update is not None
    assert media_row.update_id == saved_update.id


def test_duplicate_media_upload_ids_are_attached_once(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload,
):
    asset = make_owned_asset(filename="duplicate.pdf")

    response = client.post(
        f"/projects/{project.id}/updates",
        json={
            **payload,
            "media_upload_ids": [str(asset.id), str(asset.id)],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert len(body["media"]) == 1


def test_owner_can_attach_media_to_existing_update(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    asset = make_owned_asset(filename="bracket.pdf")

    response = attach_media(client, project, created, asset.id)

    assert response.status_code == 201
    body = response.json()
    assert body["update_id"] == created["id"]
    assert body["filename"] == "bracket.pdf"

    with Session(engine) as session:
        assert session.get(FileAsset, asset.id).attached is True
        assert session.scalar(
            select(UpdateMedia).where(
                UpdateMedia.update_id == uuid.UUID(created["id"])
            )
        ) is not None


def test_owner_lists_update_media(
    client: TestClient,
    project: Project,
    owner: User,
    make_asset,
    payload,
):
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    asset = make_asset(owner, filename="notes.pdf")
    attach_media(client, project, created, asset.id)

    response = client.get(
        f"/projects/{project.id}/updates/{created['id']}/media"
    )

    assert response.status_code == 200
    assert [item["filename"] for item in response.json()] == ["notes.pdf"]


def test_media_is_in_update_read(
    client: TestClient,
    project: Project,
    owner: User,
    make_asset,
    payload,
):
    asset = make_asset(owner, filename="timeline.pdf")

    response = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    )

    assert response.status_code == 201
    assert response.json()["media"][0]["size"] == 2048


@pytest.mark.parametrize(
    "media_case",
    [
        ("frame.jpg", "image/jpeg", ("preview_url", "display_url")),
        ("walkthrough.mp4", "video/mp4", ("display_url",)),
        ("plans.pdf", "application/pdf", ("download_url",)),
        ("model.stl", "application/octet-stream", ("download_url",)),
    ],
)
def test_media_responses_include_urls_for_media_kind(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload: dict,
    media_case: tuple[str, str, tuple[str, ...]],
):
    filename, mime_type, url_fields = media_case
    asset = make_owned_asset(filename=filename, mime_type=mime_type)
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    ).json()
    media_id = created["media"][0]["id"]

    response = client.get(
        f"/projects/{project.id}/updates/{created['id']}/media"
    )

    assert response.status_code == 200
    item = next(item for item in response.json() if item["id"] == media_id)
    for field in ("preview_url", "display_url", "download_url"):
        if field in url_fields:
            assert item[field].startswith("https://media.example/")
        else:
            assert item[field] is None
    signed_keys = [
        call.args[1]
        for call in client.app.state.object_storage.presign_get.call_args_list
    ]
    if mime_type.startswith("image/"):
        assert signed_keys == [
            f"{asset.storage_key}.thumb.webp",
            f"{asset.storage_key}.display.webp",
        ]
    else:
        assert signed_keys == [asset.storage_key]


def test_signed_media_urls_expire_after_15_minutes():
    url = ObjectStorage().presign_get(
        "private-bucket",
        "update-media/key.thumb.webp",
        "image.jpg",
        inline=True,
        content_type="image/webp",
    )

    assert SIGNED_URL_TTL.total_seconds() == 15 * 60
    assert parse_qs(urlparse(url).query)["X-Amz-Expires"] == ["900"]


def test_private_update_media_urls_are_hidden_from_other_users(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload: dict,
):
    project.public = True
    object_session(project).commit()
    asset = make_owned_asset(filename="private.pdf")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={
            **payload,
            "public": False,
            "media_upload_ids": [str(asset.id)],
        },
    ).json()

    viewer_id = uuid.uuid4()
    client.app.dependency_overrides[get_optional_current_user_id] = lambda: viewer_id
    response = client.get(
        f"/projects/{project.id}/updates/{created['id']}/media"
    )

    assert response.status_code == 404


def test_public_update_media_urls_are_available_to_other_viewers(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload: dict,
):
    project.public = True
    object_session(project).commit()
    asset = make_owned_asset(filename="public.pdf")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={
            **payload,
            "public": True,
            "media_upload_ids": [str(asset.id)],
        },
    ).json()

    viewer_id = uuid.uuid4()
    client.app.dependency_overrides[get_optional_current_user_id] = lambda: viewer_id
    response = client.get(
        f"/projects/{project.id}/updates/{created['id']}/media"
    )

    assert response.status_code == 200
    assert response.json()[0]["download_url"].startswith("https://media.example/")


def test_another_users_upload_is_a_conflict(
    client: TestClient,
    project: Project,
    make_user,
    make_asset,
    payload,
):
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    someone_else = make_user("someone")
    asset = make_asset(someone_else)

    response = attach_media(client, project, created, asset.id)

    assert response.status_code == 409
    assert "can't be added" in response.json()["detail"]


def test_unavailable_upload_is_a_conflict(
    client: TestClient,
    project: Project,
    owner: User,
    make_asset,
    payload,
):
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    asset = make_asset(owner, status=UploadStatus.PENDING)

    response = attach_media(client, project, created, asset.id)

    assert response.status_code == 409


# A RESOURCE upload is a project file: it was never processed for display.
@pytest.mark.parametrize("kind", [UploadKind.PICTURE, UploadKind.RESOURCE])
def test_wrong_resource_kind_is_a_conflict(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload,
    kind: UploadKind,
):
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    asset = make_owned_asset(kind=kind)

    response = attach_media(client, project, created, asset.id)

    assert response.status_code == 409


def test_image_still_processing_cannot_be_attached(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload,
):
    asset = make_owned_asset(
        filename="frame.jpg",
        mime_type="image/jpeg",
        status=UploadStatus.PROCESSING,
    )
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()

    assert attach_media(client, project, created, asset.id).status_code == 409
    response = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    )
    assert response.status_code == 409


def test_an_upload_can_only_be_attached_once(
    client: TestClient,
    project: Project,
    owner: User,
    make_asset,
    payload,
):
    first = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    asset = make_asset(owner)

    assert attach_media(client, project, first, asset.id).status_code == 201

    second = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    assert attach_media(client, project, second, asset.id).status_code == 409


def test_owner_can_delete_update_media_and_stored_asset(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    asset = make_owned_asset(filename="remove-me.pdf")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    ).json()
    media_id = created["media"][0]["id"]

    response = client.delete(
        f"/projects/{project.id}/updates/{created['id']}/media/{media_id}"
    )

    assert response.status_code == 204
    client.app.state.object_storage.delete_object.assert_called_once_with(
        UPLOAD_KINDS[asset.kind].bucket,
        asset.storage_key,
    )
    with Session(engine) as session:
        assert session.get(FileAsset, asset.id) is None
        assert session.get(UpdateMedia, uuid.UUID(media_id)) is None


def test_deleting_an_image_also_deletes_its_variants(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload,
):
    asset = make_owned_asset(filename="frame.jpg", mime_type="image/jpeg")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    ).json()
    media_id = created["media"][0]["id"]

    response = client.delete(
        f"/projects/{project.id}/updates/{created['id']}/media/{media_id}"
    )

    assert response.status_code == 204
    bucket = UPLOAD_KINDS[asset.kind].bucket
    deleted = {
        call.args
        for call in client.app.state.object_storage.delete_object.call_args_list
    }
    assert deleted == {
        (bucket, asset.storage_key),
        (bucket, f"{asset.storage_key}.thumb.webp"),
        (bucket, f"{asset.storage_key}.display.webp"),
    }


def test_media_cannot_be_deleted_through_another_update(
    client: TestClient,
    project: Project,
    make_owned_asset,
    payload,
):
    asset = make_owned_asset()
    first = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(asset.id)]},
    ).json()
    second = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()

    response = client.delete(
        f"/projects/{project.id}/updates/{second['id']}"
        f"/media/{first['media'][0]['id']}"
    )

    assert response.status_code == 404


def test_non_owner_cannot_delete_update_media(
    api,
    project: Project,
    make_owned_asset,
    make_user,
    payload,
):
    api.dependency_overrides[get_current_user_id] = lambda: project.author_id
    api.dependency_overrides[get_optional_current_user_id] = (
        lambda: project.author_id
    )
    with TestClient(api) as owner_client:
        asset = make_owned_asset()
        created = owner_client.post(
            f"/projects/{project.id}/updates",
            json={**payload, "media_upload_ids": [str(asset.id)]},
        ).json()

    intruder = make_user("media-delete-intruder")
    api.dependency_overrides[get_current_user_id] = lambda: intruder.id
    api.dependency_overrides[get_optional_current_user_id] = lambda: intruder.id
    with TestClient(api) as intruder_client:
        response = intruder_client.delete(
            f"/projects/{project.id}/updates/{created['id']}"
            f"/media/{created['media'][0]['id']}"
        )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_delete_update_media(
    api,
    project: Project,
    owner: User,
    make_owned_asset,
    payload,
):
    api.dependency_overrides[get_current_user_id] = lambda: owner.id
    api.dependency_overrides[get_optional_current_user_id] = lambda: owner.id
    with TestClient(api) as owner_client:
        asset = make_owned_asset()
        created = owner_client.post(
            f"/projects/{project.id}/updates",
            json={**payload, "media_upload_ids": [str(asset.id)]},
        ).json()

    api.dependency_overrides.pop(get_current_user_id)
    with TestClient(api) as anonymous_client:
        response = anonymous_client.delete(
            f"/projects/{project.id}/updates/{created['id']}"
            f"/media/{created['media'][0]['id']}"
        )

    assert response.status_code == 401


def test_non_owner_cannot_attach_media(
    api,
    project: Project,
    make_user,
    make_owned_asset,
    payload,
):
    api.dependency_overrides[get_current_user_id] = lambda: project.author_id
    api.dependency_overrides[get_optional_current_user_id] = (
        lambda: project.author_id
    )
    with TestClient(api) as owner_client:
        create_response = owner_client.post(
            f"/projects/{project.id}/updates",
            json=payload,
        )
        assert create_response.status_code == 201
        created = create_response.json()

    asset = make_owned_asset()
    intruder = make_user("intruder")
    api.dependency_overrides[get_current_user_id] = lambda: intruder.id
    api.dependency_overrides[get_optional_current_user_id] = lambda: intruder.id

    with TestClient(api) as intruder_client:
        response = intruder_client.post(
            f"/projects/{project.id}/updates/{created['id']}/media",
            json={"upload_id": str(asset.id)},
        )

    assert response.status_code == 403


def test_deleting_update_cascades_media(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    assets = [
        make_owned_asset(filename="first.pdf"),
        make_owned_asset(filename="second.pdf"),
    ]
    created = client.post(
        f"/projects/{project.id}/updates",
        json={
            **payload,
            "media_upload_ids": [str(asset.id) for asset in assets],
        },
    ).json()

    response = client.delete(
        f"/projects/{project.id}/updates/{created['id']}"
    )

    assert response.status_code == 204
    update_id = uuid.UUID(created["id"])
    storage = client.app.state.object_storage
    assert storage.delete_object.call_count == len(assets)
    assert {
        call.args
        for call in storage.delete_object.call_args_list
    } == {
        (UPLOAD_KINDS[asset.kind].bucket, asset.storage_key)
        for asset in assets
    }
    with Session(engine) as session:
        assert session.get(Update, update_id) is None
        assert session.scalar(select(UpdateMedia)) is None
        assert all(session.get(FileAsset, asset.id) is None for asset in assets)


def test_edit_update_attaches_media_upload_ids(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    first = make_owned_asset(filename="existing.pdf")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(first.id)]},
    ).json()
    added = make_owned_asset(filename="added.png", mime_type="image/png")

    response = client.patch(
        f"/projects/{project.id}/updates/{created['id']}",
        json={"media_upload_ids": [str(added.id), str(added.id)]},
    )

    assert response.status_code == 200
    body = response.json()
    assert [item["filename"] for item in body["media"]] == [
        "existing.pdf",
        "added.png",
    ]
    with Session(engine) as session:
        assert session.get(FileAsset, added.id).attached is True


def test_edit_update_rolls_back_when_media_upload_is_unavailable(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    created = client.post(
        f"/projects/{project.id}/updates",
        json=payload,
    ).json()
    pending = make_owned_asset(status=UploadStatus.PENDING)

    response = client.patch(
        f"/projects/{project.id}/updates/{created['id']}",
        json={"title": "Should not save", "media_upload_ids": [str(pending.id)]},
    )

    assert response.status_code == 409
    assert "can't be added" in response.json()["detail"]
    with Session(engine) as session:
        saved = session.get(Update, uuid.UUID(created["id"]))
        assert saved is not None
        assert saved.title == payload["title"]
        assert session.scalar(select(UpdateMedia)) is None


def test_edit_update_deletes_and_replaces_media(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    first = make_owned_asset(filename="old.png", mime_type="image/png")
    kept = make_owned_asset(filename="kept.pdf")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(first.id), str(kept.id)]},
    ).json()
    first_media_id = created["media"][0]["id"]
    replacement = make_owned_asset(filename="new.png", mime_type="image/png")

    response = client.patch(
        f"/projects/{project.id}/updates/{created['id']}",
        json={
            "deleted_media_ids": [first_media_id, first_media_id],
            "media_upload_ids": [str(replacement.id)],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert [item["filename"] for item in body["media"]] == [
        "kept.pdf",
        "new.png",
    ]
    storage = client.app.state.object_storage
    bucket = UPLOAD_KINDS[first.kind].bucket
    assert {call.args for call in storage.delete_object.call_args_list} == {
        (bucket, first.storage_key),
        (bucket, f"{first.storage_key}.thumb.webp"),
        (bucket, f"{first.storage_key}.display.webp"),
    }
    with Session(engine) as session:
        assert session.get(FileAsset, first.id) is None
        assert session.get(FileAsset, kept.id) is not None
        assert session.get(FileAsset, replacement.id).attached is True


def test_edit_update_rolls_back_when_deleted_media_is_missing(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    existing = make_owned_asset(filename="existing.pdf")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(existing.id)]},
    ).json()

    response = client.patch(
        f"/projects/{project.id}/updates/{created['id']}",
        json={
            "title": "Should not save",
            "deleted_media_ids": [str(uuid.uuid4())],
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Update media not found"
    client.app.state.object_storage.delete_object.assert_not_called()
    with Session(engine) as session:
        saved = session.get(Update, uuid.UUID(created["id"]))
        assert saved is not None
        assert saved.title == payload["title"]
        assert session.get(FileAsset, existing.id) is not None


def test_edit_update_rolls_back_deletion_when_replacement_is_unavailable(
    client: TestClient,
    engine,
    project: Project,
    make_owned_asset,
    payload,
):
    existing = make_owned_asset(filename="existing.png", mime_type="image/png")
    created = client.post(
        f"/projects/{project.id}/updates",
        json={**payload, "media_upload_ids": [str(existing.id)]},
    ).json()
    existing_media_id = created["media"][0]["id"]
    pending = make_owned_asset(status=UploadStatus.PENDING)

    response = client.patch(
        f"/projects/{project.id}/updates/{created['id']}",
        json={
            "deleted_media_ids": [existing_media_id],
            "media_upload_ids": [str(pending.id)],
        },
    )

    assert response.status_code == 409
    client.app.state.object_storage.delete_object.assert_not_called()
    with Session(engine) as session:
        assert session.get(FileAsset, existing.id) is not None
        assert session.get(UpdateMedia, uuid.UUID(existing_media_id)) is not None
