# AI declaration: Below 50% AI-generated
import enum


class UploadKind(str, enum.Enum):
    PICTURE = "PICTURE"
    RESOURCE = "RESOURCE"
    UPDATE_MEDIA = "UPDATE_MEDIA"
    PROJECT_BANNER = "PROJECT_BANNER"


class UploadStatus(str, enum.Enum):
    PENDING = "PENDING"
    # Verified, and its images are being processed in the background.
    PROCESSING = "PROCESSING"
    READY = "READY"
    FAILED = "FAILED"
