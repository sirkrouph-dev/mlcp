class InvalidSyntaxError(Exception):
    """Raised when an MLSCP command cannot be parsed."""
    pass


class ValidationError(Exception):
    """Raised when a parsed command fails semantic validation."""
    pass
