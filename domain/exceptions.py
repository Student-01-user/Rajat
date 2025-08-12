from __future__ import annotations

from typing import Any, Dict, Optional


__all__ = [
    "DomainError",
    "ValidationError",
    "AuthorizationError",
    "NotFoundError",
    "BusinessRuleError",
]


class DomainError(Exception):
    """
    Base class for all domain-specific errors.
    A human-readable message shall be provided, with optional structured details.
    """

    def __init__(self, message: str, *, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.message: str = message
        self.details: Dict[str, Any] = details or {}

    def __str__(self) -> str:  # pragma: no cover
        if self.details:
            return f"{self.message} | details={self.details}"
        return self.message


class ValidationError(DomainError):
    """
    Input validation shall be enforced with this error when constraints are violated.
    """


class AuthorizationError(DomainError):
    """
    Permission checks shall raise this error when an actor lacks authority.
    """


class NotFoundError(DomainError):
    """
    Missing entities or lookups shall raise this error.
    """


class BusinessRuleError(DomainError):
    """
    Invariant or workflow violations shall raise this error.
    """
