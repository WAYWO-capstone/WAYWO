# AI declaration: No substantial AI-generated code
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
