# AI declaration: 50% or more AI-generated
"""Serves the signed links of the local storage backend, the way R2 does.

Only mounted when STORAGE_BACKEND=local, and left out of the OpenAPI schema:
the browser reaches these routes through links the API hands out, never
through the generated client.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, Response

from app.core.config import settings
from app.media.dependencies import get_object_storage
from app.media.local_storage import (
    InvalidStoragePathError,
    LocalObjectStorage,
    SignedGetQuery,
)

router = APIRouter(prefix="/local-storage", include_in_schema=False)

_REJECTED = "The upload link expired or was rejected."


def get_local_storage() -> LocalObjectStorage:
    storage = get_object_storage()
    if not isinstance(storage, LocalObjectStorage):
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return storage


LocalStorage = Annotated[LocalObjectStorage, Depends(get_local_storage)]


@router.put("/{bucket}/{key:path}")
async def put_object(  # pylint: disable=too-many-arguments,too-many-positional-arguments
    bucket: str,
    key: str,
    request: Request,
    storage: LocalStorage,
    expires: int,
    signature: str,
    content_type: Annotated[str, Header()] = "",
    if_none_match: Annotated[str, Header()] = "",
) -> Response:
    """Store an upload sent to a link from presign_put."""
    # R2 signs If-None-Match too, so a request without it fails like a bad signature.
    if if_none_match != "*" or not storage.verify_put(
        bucket, key, content_type, expires, signature
    ):
        raise HTTPException(status.HTTP_403_FORBIDDEN, _REJECTED)
    body = await request.body()
    try:
        stored = await run_in_threadpool(
            storage.put_object_if_absent, bucket, key, body, content_type
        )
    except InvalidStoragePathError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND) from exc
    if not stored:
        raise HTTPException(status.HTTP_412_PRECONDITION_FAILED)
    return Response(status_code=status.HTTP_200_OK)


@router.get("/{bucket}/{key:path}")
def get_object(  # pylint: disable=too-many-arguments,too-many-positional-arguments
    bucket: str,
    key: str,
    storage: LocalStorage,
    expires: int | None = None,
    signature: str | None = None,
    disposition: str = "",
    response_type: Annotated[str, Query(alias="type")] = "",
) -> FileResponse:
    """Serve a file: anyone may read the public bucket, others need a signed link."""
    signed = signature is not None and expires is not None
    if signed:
        query = SignedGetQuery(expires, signature, disposition, response_type)
        if not storage.verify_get(bucket, key, query):
            raise HTTPException(status.HTTP_403_FORBIDDEN)
    elif bucket != settings.r2_bucket_name:
        raise HTTPException(status.HTTP_403_FORBIDDEN)

    try:
        stored = storage.head_object(bucket, key)
        path = storage.object_path(bucket, key)
    except InvalidStoragePathError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND) from exc
    if stored is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    headers = {"X-Content-Type-Options": "nosniff"}
    if signed and disposition:
        headers["Content-Disposition"] = disposition
    return FileResponse(
        path,
        media_type=(signed and response_type) or stored.content_type or None,
        headers=headers,
    )
