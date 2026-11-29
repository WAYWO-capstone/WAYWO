"""Turns an uploaded image into the WebP versions shown on the site.

Pure functions: no database or storage, so they are easy to test.
"""

import math
import threading
from dataclasses import dataclass
from io import BytesIO
from typing import BinaryIO

from PIL import Image, ImageOps

from app.media.kinds import IMAGE_FORMATS, ImageVariant

# Images with more pixels are refused before being decoded. 25 MP covers phone
# photos (12-24 MP) and keeps a decoded image near 100 MB, since the API runs
# on an instance with about 512 MB of memory.
MAX_PIXELS = 25_000_000
IMAGE_PROCESSING_SLOT = threading.BoundedSemaphore(1)

# Tried in order until a variant fits its max_bytes.
_WEBP_QUALITIES = (80, 70, 60)
# Pillow's default, 0, is fastest but largest; 6 is much slower for files only
# slightly smaller than 4.
_WEBP_METHOD = 4


class ImageProcessingError(Exception):
    """The file can't be processed: not a valid image, too large, or too big to fit."""


@dataclass(frozen=True)
class RenderedVariant:
    variant: ImageVariant
    content: bytes
    width: int
    height: int


@dataclass(frozen=True)
class PercentageCrop:
    x: float
    y: float
    width: float
    height: float


def render_variants(
    source: BinaryIO,
    mime_type: str,
    variants: tuple[ImageVariant, ...],
) -> list[RenderedVariant]:
    """Decode the image once and encode each variant as WebP.

    The variants keep the colour profile but no EXIF or XMP metadata, so a
    photo's GPS location is never published. They are turned the right way up
    first, since dropping EXIF also drops the orientation tag.
    """
    if not variants:
        return []
    try:
        # formats= stops Pillow from trying other decoders, so a file is only
        # read as the type it was uploaded as.
        with Image.open(source, formats=[IMAGE_FORMATS[mime_type]]) as image:
            width, height = image.size
            if width * height > MAX_PIXELS:
                raise ImageProcessingError(
                    f"Image is {width}x{height}, over {MAX_PIXELS} pixels"
                )
            if image.format == "JPEG":
                _decode_smaller(image, max(variant.max_side for variant in variants))
            upright = ImageOps.exif_transpose(image)
            icc_profile = image.info.get("icc_profile")
            prepared = _web_mode(upright)
            return [
                _render(prepared, variant, icc_profile) for variant in variants
            ]
    except (OSError, ValueError, EOFError, Image.DecompressionBombError) as exc:
        # OSError includes UnidentifiedImageError and truncated files.
        raise ImageProcessingError(str(exc)) from exc


def render_crop(
    source: BinaryIO,
    mime_type: str,
    crop: PercentageCrop,
    max_side: int = 2400,
) -> bytes:
    """Render a percentage-based crop as WebP, keeping the uploaded source intact."""
    try:
        with Image.open(source, formats=[IMAGE_FORMATS[mime_type]]) as image:
            if image.width * image.height > MAX_PIXELS:
                raise ImageProcessingError(
                    f"Image is {image.width}x{image.height}, over {MAX_PIXELS} pixels"
                )
            upright = ImageOps.exif_transpose(image)
            cropped = _web_mode(_crop_percentage(upright, crop))
            return _encode_crop(
                cropped,
                image.info.get("icc_profile"),
                max_side,
            )
    except (OSError, ValueError, EOFError, Image.DecompressionBombError) as exc:
        raise ImageProcessingError(str(exc)) from exc


def _crop_percentage(image: Image.Image, crop: PercentageCrop) -> Image.Image:
    image_width, image_height = image.size
    left = min(image_width - 1, round(image_width * crop.x / 100))
    top = min(image_height - 1, round(image_height * crop.y / 100))
    right = min(image_width, round(image_width * (crop.x + crop.width) / 100))
    bottom = min(image_height, round(image_height * (crop.y + crop.height) / 100))
    return image.crop(
        (
            left,
            top,
            max(left + 1, right),
            max(top + 1, bottom),
        )
    )


def _encode_crop(
    image: Image.Image,
    icc_profile: bytes | None,
    max_side: int,
) -> bytes:
    image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(
        buffer,
        "WEBP",
        quality=85,
        method=_WEBP_METHOD,
        exif=b"",
        xmp=b"",
        icc_profile=icc_profile or b"",
    )
    return buffer.getvalue()


def _decode_smaller(image: Image.Image, longest_side: int) -> None:
    """Have a JPEG decode at 1/2, 1/4 or 1/8 scale when that's still big enough.

    Saves most of the memory and time for large photos. draft() keeps both
    sides at least as large as requested, so the request follows the image's
    shape: a square one would stop a landscape photo from being reduced.
    """
    width, height = image.size
    scale = longest_side / max(width, height)
    if scale < 1:
        image.draft(
            "RGB", (math.ceil(width * scale), math.ceil(height * scale))
        )


def _web_mode(image: Image.Image) -> Image.Image:
    """RGBA when the image has transparency, RGB otherwise (CMYK, palette...)."""
    has_alpha = image.mode in ("RGBA", "LA", "PA") or (
        image.mode == "P" and "transparency" in image.info
    )
    return image.convert("RGBA" if has_alpha else "RGB")


def _render(
    image: Image.Image,
    variant: ImageVariant,
    icc_profile: bytes | None,
) -> RenderedVariant:
    resized = image.copy()
    resized.thumbnail(
        (variant.max_side, variant.max_side), Image.Resampling.LANCZOS
    )
    for quality in _WEBP_QUALITIES:
        buffer = BytesIO()
        resized.save(
            buffer,
            "WEBP",
            quality=quality,
            method=_WEBP_METHOD,
            exif=b"",
            xmp=b"",
            icc_profile=icc_profile or b"",
        )
        content = buffer.getvalue()
        if variant.max_bytes is None or len(content) <= variant.max_bytes:
            return RenderedVariant(variant, content, *resized.size)
    raise ImageProcessingError(
        f"{variant.name} is over {variant.max_bytes} bytes at the lowest quality"
    )
