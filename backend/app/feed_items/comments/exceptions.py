"""Domain exceptions for comments."""


class InvalidCommentBodyError(ValueError):
    pass


class ProjectCommentsClosedError(Exception):
    pass
