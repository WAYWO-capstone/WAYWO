# AI declaration: No substantial AI-generated code
"""Request and response schemas for users and profiles."""

from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    """Payload used to create a user account."""

    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=50)
    email: EmailStr = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        username = value.strip()
        if "/" in username:
            raise ValueError("Username cannot contain '/'")
        if username.lower() == "me":
            raise ValueError("Username cannot be 'me'")
        return username

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserResponse(BaseModel):
    """Public representation of a user."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    username: str
    email: str
    created_at: datetime


class ProfileUpdate(BaseModel):
    """Fields a user can change on their own profile."""

    model_config = ConfigDict(extra="forbid")

    bio: str | None = Field(default=None, max_length=500)


class ProfileResponse(BaseModel):
    """Profile details returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    username: str
    bio: str | None
    profile_picture_link: str | None


class PublicProfileResponse(ProfileResponse):
    """Public profile details, including creator follow counts."""

    followers_count: int
    following_count: int


class AccountProfileResponse(ProfileResponse):
    """Signed-in profile, including the account email."""

    email: str
