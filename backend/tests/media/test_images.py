from io import BytesIO

import pytest
from PIL import ExifTags, Image

from app.media import images
from app.media.enums import UploadKind
from app.media.images import (
    ImageProcessingError,
    PercentageCrop,
    render_crop,
    render_variants,
)
from app.media.kinds import UPLOAD_KINDS, ImageVariant

VARIANTS = UPLOAD_KINDS[UploadKind.UPDATE_MEDIA].variants
RED = (255, 0, 0)


def encode(image: Image.Image, image_format: str, **options) -> BytesIO:
    buffer = BytesIO()
    image.save(buffer, image_format, **options)
    buffer.seek(0)
    return buffer


def phone_photo(width: int = 4000, height: int = 3000) -> BytesIO:
    """A landscape JPEG shot in portrait (orientation 6), with a GPS location.

    Its stored top-left corner is red; displayed upright, that's the top-right.
    """
    image = Image.linear_gradient("L").resize((width, height)).convert("RGB")
    image.paste(RED, (0, 0, width // 10, height // 10))
    exif = Image.Exif()
    exif[ExifTags.Base.Orientation] = 6
    exif[ExifTags.Base.GPSInfo] = {
        ExifTags.GPS.GPSLatitudeRef: "N",
        ExifTags.GPS.GPSLatitude: (45.0, 30.0, 0.0),
    }
    return encode(image, "JPEG", exif=exif, quality=90)


def opened(content: bytes) -> Image.Image:
    image = Image.open(BytesIO(content))
    image.load()
    return image


def test_phone_photo_becomes_upright_webp_versions_without_metadata():
    source = phone_photo()
    with Image.open(source) as original:
        # The upload really carries a location and an orientation.
        assert original.getexif().get_ifd(ExifTags.IFD.GPSInfo)
        assert original.getexif()[ExifTags.Base.Orientation] == 6
    source.seek(0)

    rendered = render_variants(source, "image/jpeg", VARIANTS)

    sizes = {item.variant.name: (item.width, item.height) for item in rendered}
    # Portrait, since the photo was taken in portrait.
    assert sizes == {"thumb": (300, 400), "timeline": (1200, 1600)}
    for item in rendered:
        image = opened(item.content)
        assert image.format == "WEBP"
        assert image.size == (item.width, item.height)
        assert len(image.getexif()) == 0
        assert "exif" not in image.info
        assert "xmp" not in image.info
    timeline = next(item for item in rendered if item.variant.name == "timeline")
    assert len(timeline.content) <= 500_000
    # The stored top-left corner is now displayed top-right.
    upright = opened(timeline.content).convert("RGB")
    red, green, blue = upright.getpixel((upright.width - 5, 5))
    assert red > 200 and green < 60 and blue < 60


def test_large_jpeg_is_decoded_at_a_smaller_scale(monkeypatch: pytest.MonkeyPatch):
    decoded_sizes: list[tuple[int, int]] = []
    real_transpose = images.ImageOps.exif_transpose

    def recording_transpose(image):
        decoded_sizes.append(image.size)
        return real_transpose(image)

    monkeypatch.setattr(images.ImageOps, "exif_transpose", recording_transpose)

    render_variants(phone_photo(), "image/jpeg", VARIANTS)

    # Half scale is the smallest that still gives 1600 px on the longest side.
    assert decoded_sizes == [(2000, 1500)]


def test_transparent_png_keeps_its_transparency():
    image = Image.new("RGBA", (800, 600), (0, 0, 255, 255))
    image.paste((0, 0, 0, 0), (0, 0, 400, 600))

    rendered = render_variants(encode(image, "PNG"), "image/png", VARIANTS)

    for item in rendered:
        result = opened(item.content)
        assert result.mode == "RGBA"
        assert result.getpixel((0, 0))[3] == 0


def test_cmyk_jpeg_is_converted_to_rgb():
    image = Image.new("CMYK", (600, 400), (0, 255, 255, 0))

    rendered = render_variants(encode(image, "JPEG"), "image/jpeg", VARIANTS)

    assert all(opened(item.content).mode == "RGB" for item in rendered)


def test_small_image_is_never_enlarged():
    image = Image.new("RGB", (200, 100), RED)

    rendered = render_variants(encode(image, "WEBP"), "image/webp", VARIANTS)

    assert [(item.width, item.height) for item in rendered] == [(200, 100), (200, 100)]


def test_variant_is_reencoded_at_lower_quality_until_it_fits():
    image = Image.effect_noise((600, 600), 64).convert("RGB")
    source = encode(image, "PNG").getvalue()
    unlimited = ImageVariant("full", max_side=600)
    best = render_variants(BytesIO(source), "image/png", (unlimited,))[0]

    limited = ImageVariant("full", max_side=600, max_bytes=len(best.content) - 1)
    rendered = render_variants(BytesIO(source), "image/png", (limited,))[0]

    assert len(rendered.content) < len(best.content)


def test_variant_that_never_fits_fails():
    image = Image.effect_noise((600, 600), 64).convert("RGB")
    tiny = ImageVariant("full", max_side=600, max_bytes=100)

    with pytest.raises(ImageProcessingError, match="lowest quality"):
        render_variants(encode(image, "PNG"), "image/png", (tiny,))


def test_decompression_bomb_is_refused_before_decoding(monkeypatch: pytest.MonkeyPatch):
    # 144 MP that compresses to a few kilobytes.
    bomb = encode(Image.new("1", (12_000, 12_000)), "PNG")

    def fail_if_decoded(_self):
        raise AssertionError("the bomb was decoded")

    monkeypatch.setattr(Image.Image, "load", fail_if_decoded)

    with pytest.raises(ImageProcessingError, match="pixels"):
        render_variants(bomb, "image/png", VARIANTS)


def test_pixel_limit_is_applied(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(images, "MAX_PIXELS", 99)

    with pytest.raises(ImageProcessingError, match="pixels"):
        render_variants(encode(Image.new("RGB", (10, 10)), "PNG"), "image/png", VARIANTS)


def test_file_that_is_not_the_declared_type_is_refused():
    png = encode(Image.new("RGB", (50, 50)), "PNG")

    with pytest.raises(ImageProcessingError):
        render_variants(png, "image/jpeg", VARIANTS)


def test_truncated_image_is_refused():
    content = phone_photo(800, 600).getvalue()

    with pytest.raises(ImageProcessingError):
        render_variants(BytesIO(content[: len(content) // 2]), "image/jpeg", VARIANTS)


def test_no_variants_renders_nothing():
    assert render_variants(BytesIO(b"not even read"), "image/png", ()) == []


def test_render_crop_uses_percentage_area_and_strips_source_metadata():
    image = Image.new("RGB", (200, 100), RED)
    image.paste((0, 0, 255), (100, 0, 200, 100))

    rendered = render_crop(
        encode(image, "PNG"),
        "image/png",
        PercentageCrop(x=50, y=0, width=50, height=100),
    )

    result = opened(rendered)
    assert result.format == "WEBP"
    assert result.size == (100, 100)
    assert result.getpixel((0, 0))[2] > 200
    assert len(result.getexif()) == 0
    small = render_crop(
        encode(image, "PNG"),
        "image/png",
        PercentageCrop(x=25, y=0, width=50, height=100),
        max_side=50,
    )
    assert opened(small).size == (50, 50)
