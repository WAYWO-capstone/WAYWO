# AI declaration: No substantial AI-generated code
"""Domain exceptions for authentication."""


class AuthenticationError(ValueError):
    """Raised when supplied authentication credentials are invalid."""


class DuplicateIdentityError(ValueError):
    """Raised when an email or username is already registered."""


class InvalidTokenError(ValueError):
    """Raised when a token is invalid or cannot be decoded."""
