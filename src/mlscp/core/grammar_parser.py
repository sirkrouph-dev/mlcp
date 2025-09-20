#!/usr/bin/env python3
"""MLSCP Grammar Parser - Error handling and validation for MLSCP commands.

This module provides error classes and validation utilities that match the ABNF specification.
"""

from typing import Dict, List, Optional


class InvalidSyntaxError(Exception):
    """Raised when an MLSCP command cannot be parsed."""
    
    def __init__(self, message: str, error_code: str = "syntax"):
        super().__init__(message)
        self.error_code = error_code
        self.message = message


class ValidationError(Exception):
    """Raised when a parsed command fails semantic validation."""
    
    def __init__(self, message: str, error_code: str = "validation"):
        super().__init__(message)
        self.error_code = error_code
        self.message = message


class TargetNotFoundError(Exception):
    """Raised when a target abbreviation cannot be resolved."""
    
    def __init__(self, message: str, suggestions: Optional[List[str]] = None):
        super().__init__(message)
        self.error_code = "not-found"
        self.message = message
        self.suggestions = suggestions or []


class CollisionError(Exception):
    """Raised when target abbreviations collide."""
    
    def __init__(self, message: str, conflicting_targets: Optional[List[str]] = None):
        super().__init__(message)
        self.error_code = "collision"
        self.message = message
        self.conflicting_targets = conflicting_targets or []


class TimeoutError(Exception):
    """Raised when command execution times out."""
    
    def __init__(self, message: str):
        super().__init__(message)
        self.error_code = "timeout"
        self.message = message


def format_error_response(error_code: str, error_message: str) -> Dict[str, str]:
    """Format an error response according to ABNF spec.
    
    Returns:
        Dict with 'error_code' and 'error_message' keys matching ABNF error-response format.
    """
    return {
        "error_code": error_code,
        "error_message": error_message,
        "formatted": f"ERR {error_code} {error_message}"
    }


def validate_target_length(target: str, max_length: int = 50) -> None:
    """Validate target length according to grammar constraints.
    
    Args:
        target: Target string to validate
        max_length: Maximum allowed length (default 50 per ABNF)
        
    Raises:
        ValidationError: If target exceeds max_length
    """
    if len(target) > max_length:
        raise ValidationError(f"Target too long: {target} (max {max_length} characters)")


def validate_line_number(line_no: int) -> None:
    """Validate line number is positive.
    
    Args:
        line_no: Line number to validate
        
    Raises:
        InvalidSyntaxError: If line number is invalid
    """
    if line_no < 1:
        raise InvalidSyntaxError(f"Invalid line number: {line_no}")


# Error code constants matching ABNF specification
ERROR_CODES = {
    "SYNTAX": "syntax",
    "VALIDATION": "validation", 
    "NOT_FOUND": "not-found",
    "COLLISION": "collision",
    "TIMEOUT": "timeout"
}
