# AI declaration: Below 50% AI-generated 
import unicodedata
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

MAX_RESOURCE_DESCRIPTION_LENGTH = 1000

# Newlines and tabs are allowed so makers can format a description; every
# other control character (Unicode category Cc: C0 like NUL, which PostgreSQL
# rejects, DEL, and C1 like U+0085 NEXT LINE) is not.
_ALLOWED_CONTROL_CHARACTERS = frozenset("\n\r\t")


def normalize_description(value: str | None) -> str:
    """Trim a resource description and check it; missing or blank becomes ""."""
    if value is None:
        return ""
    # Checked before strip(), which would otherwise silently drop controls it
    # counts as whitespace (U+0085, U+001C-U+001F) from the edges.
    if any(
        unicodedata.category(char) == "Cc"
        and char not in _ALLOWED_CONTROL_CHARACTERS
        for char in value
    ):
        raise ValueError("The description contains characters that aren't allowed.")
    description = value.strip()
    if len(description) > MAX_RESOURCE_DESCRIPTION_LENGTH:
        raise ValueError(
            "Keep the description to "
            f"{MAX_RESOURCE_DESCRIPTION_LENGTH} characters or fewer."
        )
    return description


class ResourceCreate(BaseModel):
    upload_id: uuid.UUID
    # Defaults to the file name when left out or blank.
    title: str | None = Field(default=None, max_length=200)
    # Optional: what the file is and what it is used for.
    description: str | None = None

    @field_validator("title")
    @classmethod
    def blank_title_means_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @field_validator("description")
    @classmethod
    def check_description(cls, value: str | None) -> str:
        return normalize_description(value)


class ResourceEdit(BaseModel):
    """Changes to a resource. A field left out is kept as it is."""

    model_config = ConfigDict(extra="forbid")

    # Send "" (or null) to clear the description.
    description: str | None = None

    @field_validator("description")
    @classmethod
    def check_description(cls, value: str | None) -> str:
        return normalize_description(value)


class ResourceRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    description: str
    created_at: datetime
    filename: str
    mime_type: str
    size: int

class ResourceDownload(BaseModel):
    download_url: str

class ResourceLinkCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    url: HttpUrl = Field(max_length=2048)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        title = value.strip()
        if not title:
            raise ValueError("Enter a title for this link.")
        return title


class ResourceLinkRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    url: HttpUrl
    created_at: datetime
