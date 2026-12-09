# AI declaration: No substantial AI-generated code
"""Business logic for users and profiles."""

from fastapi import BackgroundTasks

from app.accounts.users.exceptions import ProfilePictureNotFoundError
from app.accounts.users.models import Profile, User
from app.accounts.users.repository import UserRepository
from app.accounts.users.schemas import (
    AccountProfileResponse,
    ProfileResponse,
    ProfileUpdate,
)
from app.media.exceptions import ImageTooLargeError
from app.media.service import ObjectStorage, profile_picture_url

MAX_PROFILE_PICTURE_BYTES = 5 * 1024 * 1024


class UserService:
    """Reads and updates a user's profile."""

    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def get_profile(self, user: User) -> ProfileResponse:
        """Return the profile for a user, with empty details when none is saved."""

        profile = self._users.get_profile(user.id)
        return self._response(user, profile)

    def get_account_profile(self, user: User) -> AccountProfileResponse:
        """Return the signed-in user's profile, including their email."""

        profile = self.get_profile(user)
        return AccountProfileResponse(
            username=profile.username,
            bio=profile.bio,
            profile_picture_link=profile.profile_picture_link,
            email=user.email,
        )

    def update_profile(self, user: User, payload: ProfileUpdate) -> ProfileResponse:
        """Change the bio. Leave it out to keep the current value."""

        profile = self._users.get_profile(user.id)
        if profile is None:
            profile = Profile(user_id=user.id)
        if "bio" in payload.model_fields_set:
            profile.bio = payload.bio
        saved = self._users.save_profile(profile)
        return self._response(user, saved)

    def set_profile_picture(
        self,
        user: User,
        content: bytes,
        content_type: str,
        storage: ObjectStorage,
        background_tasks: BackgroundTasks,
    ) -> ProfileResponse:
        """Upload a profile picture and save its key.

        The previous picture is deleted in the background, after the new key
        is committed, so a failed save never leaves the profile without one.
        """

        if len(content) > MAX_PROFILE_PICTURE_BYTES:
            raise ImageTooLargeError("Profile picture must be 5 MB or smaller")
        key = storage.upload_profile_picture(user.id, content, content_type)
        profile = self._users.get_profile(user.id)
        if profile is None:
            profile = Profile(user_id=user.id)
        previous_key = profile.profile_picture_key
        profile.profile_picture_key = key
        saved = self._users.save_profile(profile)
        if previous_key is not None and previous_key != key:
            background_tasks.add_task(storage.delete_profile_picture, previous_key)
        return self._response(user, saved)

    def delete_profile_picture(
        self,
        user: User,
        storage: ObjectStorage,
        background_tasks: BackgroundTasks,
    ) -> None:
        """Clear the profile picture and delete it after the change is committed."""

        profile = self._users.get_profile(user.id)
        if profile is None or profile.profile_picture_key is None:
            raise ProfilePictureNotFoundError("You do not have a profile picture")
        key = profile.profile_picture_key
        profile.profile_picture_key = None
        self._users.save_profile(profile)
        background_tasks.add_task(storage.delete_profile_picture, key)

    def _response(self, user: User, profile: Profile | None) -> ProfileResponse:
        return ProfileResponse(
            username=user.username,
            bio=None if profile is None else profile.bio,
            profile_picture_link=profile_picture_url(
                None if profile is None else profile.profile_picture_key
            ),
        )
