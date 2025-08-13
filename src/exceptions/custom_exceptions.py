class DatabaseError(Exception):
    """Raised when database operations fail"""

    pass


class NotFoundError(Exception):
    """Raised when requested resource is not found"""

    pass


class ValidationError(Exception):
    """Raised when validation fails"""

    pass


class DuplicateError(Exception):
    """Raised when duplicate entry is attempted"""

    pass
