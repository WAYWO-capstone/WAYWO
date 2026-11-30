"""Upload rules per kind. This is the only place to change what can be uploaded."""

from dataclasses import dataclass

from app.core.config import settings
from app.media.enums import UploadKind

MEGABYTE = 1024 * 1024
OCTET_STREAM = "application/octet-stream"

# Refused for every kind, whatever type the browser declares, because a downloaded
# copy would keep its name and could run or render on the downloader's machine.
BLOCKED_EXTENSIONS = frozenset({".exe", ".html", ".htm", ".js"})


@dataclass(frozen=True)
class ImageVariant:
    """A WebP copy of an uploaded image, sized for where it is displayed."""

    name: str
    # Longest side, in pixels. Smaller images are never enlarged.
    max_side: int
    # When set, the variant is re-encoded at lower quality until it fits.
    max_bytes: int | None = None


@dataclass(frozen=True)
class UploadKindConfig:
    max_size: int
    allowed_mime: tuple[str, ...]
    # Files allowed only by extension are stored as application/octet-stream,
    # so browsers always download them instead of opening them.
    allowed_extensions: tuple[str, ...]
    storage_prefix: str
    bucket: str
    # Images of this kind are processed into these versions before becoming
    # READY. Their originals are deleted unless explicitly retained.
    variants: tuple[ImageVariant, ...] = ()
    retain_original: bool = False


# The image types Pillow checks and processes, with the format it must detect.
IMAGE_FORMATS = {
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/webp": "WEBP",
}
_IMAGE_TYPES = tuple(IMAGE_FORMATS)
PROJECT_BANNER_VARIANT = ImageVariant("banner", max_side=2400)

# Updates take the same files as project resources; only their images are processed.
_ATTACHMENT_MIME = (
    "application/pdf",
    "application/zip",
    # What Chrome and Edge on Windows send for .zip files.
    "application/x-zip-compressed",
    *_IMAGE_TYPES,
    "text/plain",
    "text/markdown",
    "video/mp4",
)
_ATTACHMENT_EXTENSIONS = (
    ".md", ".stl", ".obj", ".3mf", ".step", ".stp", ".f3d", ".dxf",
    ".svg", ".gcode", ".ino", ".kicad_pcb", ".kicad_sch",
)

UPLOAD_KINDS: dict[UploadKind, UploadKindConfig] = {
    UploadKind.PICTURE: UploadKindConfig(
        max_size=5 * MEGABYTE,
        allowed_mime=_IMAGE_TYPES,
        allowed_extensions=(),
        storage_prefix="pictures",
        bucket=settings.r2_bucket_name,
    ),
    UploadKind.RESOURCE: UploadKindConfig(
        max_size=50 * MEGABYTE,
        allowed_mime=_ATTACHMENT_MIME,
        allowed_extensions=_ATTACHMENT_EXTENSIONS,
        storage_prefix="resources",
        bucket=settings.r2_private_bucket_name,
    ),
    UploadKind.UPDATE_MEDIA: UploadKindConfig(
        max_size=50 * MEGABYTE,
        allowed_mime=_ATTACHMENT_MIME,
        allowed_extensions=_ATTACHMENT_EXTENSIONS,
        storage_prefix="update-media",
        bucket=settings.r2_private_bucket_name,
        variants=(
            # A small preview.
            ImageVariant("thumb", max_side=400),
            # The image at full display size.
            ImageVariant("display", max_side=1600, max_bytes=500_000),
        ),
    ),
    UploadKind.PROJECT_BANNER: UploadKindConfig(
        max_size=20 * MEGABYTE,
        allowed_mime=_IMAGE_TYPES,
        allowed_extensions=(),
        storage_prefix="project-banners",
        bucket=settings.r2_private_bucket_name,
        variants=(PROJECT_BANNER_VARIANT,),
        retain_original=True,
    ),

}


def variants_for(kind: UploadKind, mime_type: str) -> tuple[ImageVariant, ...]:
    """The versions to make of a file: none unless it's an image of a kind that has them."""
    if mime_type not in IMAGE_FORMATS:
        return ()
    return UPLOAD_KINDS[kind].variants


def variant_key(storage_key: str, variant: ImageVariant) -> str:
    """Where a variant is stored, derived from its original's key."""
    return f"{storage_key}.{variant.name}.webp"


def file_extension(filename: str) -> str:
    """Lowercased extension with its dot: "Bracket.STL" gives ".stl".

    Empty for names with no dot, or whose only dot is the first character
    (".env"), the same as the frontend's fileExtension.
    """
    dot = filename.rfind(".")
    return filename[dot:].lower() if dot > 0 else ""


def resolve_mime(
    rules: UploadKindConfig, filename: str, mime_type: str
) -> str | None:
    """The type to store the file with, or None when the file isn't allowed."""
    extension = file_extension(filename)
    if extension in BLOCKED_EXTENSIONS:
        return None
    declared = mime_type.split(";", 1)[0].strip().lower()
    if declared and declared in rules.allowed_mime:
        return declared
    if extension in rules.allowed_extensions:
        return OCTET_STREAM
    return None


def format_megabytes(size: int) -> str:
    """"50 MB", "4.5 MB": the same wording as the frontend's size errors."""
    return f"{round(size / MEGABYTE, 1):g} MB"
