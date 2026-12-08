# AI declaration: 50% or more AI-generated
"""Domain exceptions for comments."""


class InvalidCommentBodyError(ValueError):
    pass


class ProjectCommentsClosedError(Exception):
    pass
