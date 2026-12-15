# AI declaration: 50% or more AI-generated
"""Object storage on the local disk, for test runs and development without R2.

Switched on by STORAGE_BACKEND=local. It keeps R2's contract with the browser:
uploads go to a signed PUT link that only works once, with the signed
Content-Type, and private files are only served through signed GET links.
app.media.local_storage_router serves those links.
"""

import hashlib
import hmac
import json
import shutil
import time
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO
from urllib.parse import quote, urlencode

from app.core.config import settings
from app.media.service import SIGNED_URL_TTL, ObjectStorage, StoredObject


class InvalidStoragePathError(ValueError):
    """A bucket or key that would point outside the storage folder."""


@dataclass(frozen=True)
class SignedGetQuery:
    """The parts of a download link that its signature covers."""

    expires: int
    signature: str
    disposition: str = ""
    content_type: str = ""


class LocalObjectStorage(ObjectStorage):
    """Stores each object as a file, with its content type in a twin file."""

    # The boto3 client the parent builds is never needed here.
    def __init__(  # pylint: disable=super-init-not-called
        self,
        root: Path | str | None = None,
        base_url: str | None = None,
        secret: str | None = None,
    ) -> None:
        self._root = Path(root or settings.local_storage_dir).resolve()
        self._base_url = (base_url or settings.local_storage_base_url).rstrip("/")
        self._secret = (secret or settings.jwt_secret_key).encode()

    # Paths

    def _path(self, area: str, bucket: str, key: str) -> Path:
        if not bucket or "/" in bucket or bucket in {".", ".."}:
            raise InvalidStoragePathError(bucket)
        folder = (self._root / area / bucket).resolve()
        path = (folder / key).resolve()
        if not key or not path.is_relative_to(folder) or path == folder:
            raise InvalidStoragePathError(key)
        return path

    def object_path(self, bucket: str, key: str) -> Path:
        """Where an object's bytes are kept."""
        return self._path("objects", bucket, key)

    def _type_path(self, bucket: str, key: str) -> Path:
        return self._path("types", bucket, key)

    # Signing

    def _signature(self, *fields: str | int) -> str:
        message = json.dumps([str(field) for field in fields]).encode()
        return hmac.new(self._secret, message, hashlib.sha256).hexdigest()

    def _url(self, bucket: str, key: str, params: dict[str, str | int]) -> str:
        return f"{self._base_url}/{quote(bucket)}/{quote(key)}?{urlencode(params)}"

    @staticmethod
    def _expires() -> int:
        return int(time.time() + SIGNED_URL_TTL.total_seconds())

    def presign_put(self, bucket: str, key: str, content_type: str) -> str:
        expires = self._expires()
        signature = self._signature("PUT", bucket, key, expires, content_type)
        return self._url(bucket, key, {"expires": expires, "signature": signature})

    def presign_get(
        self,
        bucket: str,
        key: str,
        filename: str,
        *,
        inline: bool = False,
        content_type: str | None = None,
    ) -> str:
        mode = "inline" if inline else "attachment"
        disposition = f"{mode}; filename*=UTF-8''{quote(filename)}"
        expires = self._expires()
        params: dict[str, str | int] = {"expires": expires, "disposition": disposition}
        if content_type is not None:
            params["type"] = content_type
        params["signature"] = self._signature(
            "GET", bucket, key, expires, disposition, content_type or ""
        )
        return self._url(bucket, key, params)

    @staticmethod
    def _matches(signature: str, expected: str, expires: int) -> bool:
        return expires >= time.time() and hmac.compare_digest(signature, expected)

    def verify_put(
        self, bucket: str, key: str, content_type: str, expires: int, signature: str
    ) -> bool:
        expected = self._signature("PUT", bucket, key, expires, content_type)
        return self._matches(signature, expected, expires)

    def verify_get(
        self, bucket: str, key: str, query: SignedGetQuery
    ) -> bool:
        expected = self._signature(
            "GET", bucket, key, query.expires, query.disposition, query.content_type
        )
        return self._matches(query.signature, expected, query.expires)

    # Objects

    def head_object(self, bucket: str, key: str) -> StoredObject | None:
        path = self.object_path(bucket, key)
        if not path.is_file():
            return None
        type_path = self._type_path(bucket, key)
        content_type = type_path.read_text() if type_path.is_file() else ""
        return StoredObject(size=path.stat().st_size, content_type=content_type)

    def delete_object(self, bucket: str, key: str) -> None:
        # Like S3, deleting a missing object succeeds.
        self.object_path(bucket, key).unlink(missing_ok=True)
        self._type_path(bucket, key).unlink(missing_ok=True)

    def download_to(self, bucket: str, key: str, destination: BinaryIO) -> None:
        with self.object_path(bucket, key).open("rb") as source:
            shutil.copyfileobj(source, destination)

    def _write_type(self, bucket: str, key: str, content_type: str) -> None:
        type_path = self._type_path(bucket, key)
        type_path.parent.mkdir(parents=True, exist_ok=True)
        type_path.write_text(content_type)

    def put_object(
        self, bucket: str, key: str, body: bytes, content_type: str
    ) -> None:
        path = self.object_path(bucket, key)
        path.parent.mkdir(parents=True, exist_ok=True)
        self._write_type(bucket, key, content_type)
        temporary = path.with_name(f"{path.name}.partial")
        temporary.write_bytes(body)
        temporary.replace(path)

    def put_object_if_absent(
        self, bucket: str, key: str, body: bytes, content_type: str
    ) -> bool:
        """Store the object unless one exists already (If-None-Match: *)."""
        path = self.object_path(bucket, key)
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            file = path.open("xb")
        except FileExistsError:
            return False
        with file:
            try:
                self._write_type(bucket, key, content_type)
                file.write(body)
            except BaseException:
                path.unlink(missing_ok=True)
                raise
        return True
