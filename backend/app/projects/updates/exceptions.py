# AI declaration: Below 50% AI-generated
"""Domain exceptions for project updates."""

import uuid


class UpdateNotFoundError(Exception):
    def __init__(self, update_id: uuid.UUID):
        super().__init__(f"Update {update_id} does not exist")
        self.update_id = update_id


class UpdateNotOwnedError(Exception):
    def __init__(self, update_id: uuid.UUID):
        super().__init__(f"User does not own update {update_id}")
        self.update_id = update_id


class UpdateMediaNotFoundError(Exception):
    def __init__(self, media_id: uuid.UUID):
        super().__init__(f"Update media {media_id} does not exist")
        self.media_id = media_id


class ReferencedUpdateNotFoundError(Exception):
    def __init__(self, update_id: uuid.UUID):
        super().__init__(f"Referenced update {update_id} does not exist")
        self.update_id = update_id


class InvalidUpdateReferenceError(Exception):
    def __init__(self, update_id: uuid.UUID):
        super().__init__(f"Update {update_id} cannot reference itself")
        self.update_id = update_id


class InvalidUpdateReferenceTypeError(Exception):
    def __init__(self):
        super().__init__(
            "SOLVES and PARTIALLY_SOLVES require a SOLUTION update "
            "to reference a PROBLEM update"
        )


class DuplicateUpdateReferenceError(Exception):
    def __init__(self, update_id: uuid.UUID):
        super().__init__(f"Update {update_id} is referenced more than once")
        self.update_id = update_id
