# AI declaration: Below 50% AI-generated
"""Data access for media assets."""

import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.media.enums import UploadStatus
from app.media.models import FileAsset


class FileAssetRepository:
    """Only flushes: get_session commits at the end of the request."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, asset: FileAsset) -> FileAsset:
        self._session.add(asset)
        self._session.flush()
        return asset

    def get(self, upload_id: uuid.UUID) -> FileAsset | None:
        return self._session.get(FileAsset, upload_id)

    def get_for_update(self, upload_id: uuid.UUID) -> FileAsset | None:
        """Load the row locked until the transaction ends.

        Stops two requests from completing or attaching the same upload at once.
        """
        return self._session.scalars(
            select(FileAsset)
            .where(FileAsset.id == upload_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        ).one_or_none()

    def list_stale_processing(self, cutoff: datetime) -> list[FileAsset]:
        """PROCESSING uploads verified before the cutoff, locked for update."""
        return list(
            self._session.scalars(
                select(FileAsset)
                .where(
                    FileAsset.status == UploadStatus.PROCESSING,
                    FileAsset.uploaded_at < cutoff,
                )
                .with_for_update()
            ).all()
        )

    def delete(self, asset: FileAsset) -> None:
        self._session.delete(asset)
        self._session.flush()

    def flush(self) -> None:
        self._session.flush()
