"""Background processing of uploaded images, after /complete has verified them.

The job runs in the API process (FastAPI background tasks), so it is lost if
the server restarts mid-job: fail_interrupted_processing() runs at startup to
fail those uploads instead of leaving them PROCESSING forever.
"""

import logging
import tempfile
import threading
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy.orm import sessionmaker

from app.core.common import utcnow
from app.media.enums import UploadStatus
from app.media.images import render_variants
from app.media.kinds import (
    MEGABYTE,
    UPLOAD_KINDS,
    ImageVariant,
    variant_key,
    variants_for,
)
from app.media.repository import FileAssetRepository
from app.media.service import (
    ObjectStorage,
    StoredObjectLocation,
    remove_stored_objects,
    stored_locations,
)

_logger = logging.getLogger(__name__)

# One image at a time: decoding is the memory-hungry part, and the API runs on
# an instance with about 512 MB. Other uploads wait their turn in the background.
_job_slot = threading.BoundedSemaphore(1)

# Downloads stay in memory up to this size, then spill to a temporary file.
_SPOOL_SIZE = 8 * MEGABYTE

# A job takes seconds. Older PROCESSING uploads were interrupted by a restart.
# Not every PROCESSING upload: during a deploy the previous instance may still
# be finishing its jobs.
INTERRUPTED_AFTER = timedelta(minutes=5)


@dataclass(frozen=True)
class _Job:
    bucket: str
    # The uploaded original, which the variants' keys are derived from.
    key: str
    mime_type: str
    variants: tuple[ImageVariant, ...]


class UploadProcessor:
    """Makes the WebP variants of a PROCESSING upload, then marks it READY or FAILED."""

    def __init__(self, sessions: sessionmaker, storage: ObjectStorage) -> None:
        self._sessions = sessions
        self._storage = storage

    def process(self, upload_id: uuid.UUID) -> None:
        with _job_slot:
            self._process(upload_id)

    def _process(self, upload_id: uuid.UUID) -> None:
        job = self._load(upload_id)
        if job is None:
            return

        stored: list[StoredObjectLocation] = []
        try:
            self._store_variants(job, stored)
            outcome = UploadStatus.READY
        # Any error must end in FAILED: a crash would leave the upload PROCESSING
        # until the next restart, with the browser polling it in the meantime.
        except Exception:  # pylint: disable=broad-exception-caught
            _logger.exception("Failed to process upload %s", upload_id)
            outcome = UploadStatus.FAILED
        kept = self._finish(upload_id, outcome)

        # Only the variants are ever shown, so the original is always deleted:
        # it keeps its EXIF metadata, GPS location included. Done after the
        # commit, so a failed deletion never undoes the status.
        original = StoredObjectLocation(job.bucket, job.key)
        if kept and outcome == UploadStatus.READY:
            remove_stored_objects(self._storage, [original])
        else:
            remove_stored_objects(self._storage, [original, *stored])

    def _load(self, upload_id: uuid.UUID) -> _Job | None:
        # Short transactions: no row lock is held while talking to R2 or decoding.
        with self._sessions() as session:
            asset = FileAssetRepository(session).get(upload_id)
            if asset is None or asset.status != UploadStatus.PROCESSING:
                return None
            return _Job(
                bucket=UPLOAD_KINDS[asset.kind].bucket,
                key=asset.storage_key,
                mime_type=asset.mime_type,
                variants=variants_for(asset.kind, asset.mime_type),
            )

    def _store_variants(self, job: _Job, stored: list[StoredObjectLocation]) -> None:
        """Render and upload the variants, recording each one stored for cleanup."""
        with tempfile.SpooledTemporaryFile(max_size=_SPOOL_SIZE) as download:
            # /complete checked the size, and the signed upload link can't
            # replace the file, so this is at most the kind's max_size.
            self._storage.download_to(job.bucket, job.key, download)
            download.seek(0)
            rendered = render_variants(download, job.mime_type, job.variants)
        for image in rendered:
            key = variant_key(job.key, image.variant)
            self._storage.put_object(job.bucket, key, image.content, "image/webp")
            stored.append(StoredObjectLocation(job.bucket, key))

    def _finish(self, upload_id: uuid.UUID, outcome: UploadStatus) -> bool:
        """Save the outcome; False if the upload was deleted, or failed by the
        startup check, while it was being processed."""
        with self._sessions.begin() as session:
            asset = FileAssetRepository(session).get_for_update(upload_id)
            if asset is None or asset.status != UploadStatus.PROCESSING:
                return False
            asset.status = outcome
            return True


def fail_interrupted_processing(
    sessions: sessionmaker,
    storage: Callable[[], ObjectStorage],
    now: datetime | None = None,
) -> int:
    """Fail uploads left PROCESSING by a restart, and delete their files.

    Returns how many were failed. The user sees the upload fail and can retry.
    storage is only called when there are files to delete, so a normal startup
    never creates the R2 client (tests replace it after the app has started).
    """
    cutoff = (now or utcnow()) - INTERRUPTED_AFTER
    locations: list[StoredObjectLocation] = []
    with sessions.begin() as session:
        interrupted = FileAssetRepository(session).list_stale_processing(cutoff)
        for asset in interrupted:
            asset.status = UploadStatus.FAILED
            locations.extend(stored_locations(asset))
        count = len(interrupted)
    if locations:
        remove_stored_objects(storage(), locations)
    return count
