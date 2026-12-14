# AI declaration: Below 50% AI-generated
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal, get_session
from app.media.local_storage import LocalObjectStorage
from app.media.processing import UploadProcessor
from app.media.repository import FileAssetRepository
from app.media.service import ObjectStorage, UploadService


@lru_cache
def get_object_storage() -> ObjectStorage:
    """Cloudflare R2, or the disk when STORAGE_BACKEND=local."""

    if settings.storage_backend == "local":
        return LocalObjectStorage()
    return ObjectStorage()


def get_upload_service(
    session: Annotated[Session, Depends(get_session, scope="function")],
    storage: Annotated[ObjectStorage, Depends(get_object_storage)],
) -> UploadService:
    return UploadService(FileAssetRepository(session), storage)


def get_upload_processor(
    storage: Annotated[ObjectStorage, Depends(get_object_storage)],
) -> UploadProcessor:
    # Background jobs outlive the request, so they open their own sessions.
    return UploadProcessor(SessionLocal, storage)
