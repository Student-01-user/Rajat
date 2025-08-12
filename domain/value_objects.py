from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from typing import Final


class CustomerStatus(str, Enum):
    """Customer registration state."""
    REGISTERED = "Registered"
    WALKIN = "WalkIn"


class JobStatus(str, Enum):
    """Lifecycle states for a repair job."""
    CREATED = "CREATED"
    ASSESSED = "ASSESSED"
    COSTED = "COSTED"
    READY = "READY"
    DISPATCHED = "DISPATCHED"


# Common sentinels used across the domain
EMPTY_STR: Final[str] = ""


@dataclass(frozen=True)
class CustomerProfile:
    """
    Immutable value object carrying customer-identifying details.
    It is designed to be copied-on-change to preserve referential transparency.
    """
    id: int
    name: str
    contact: str
    status: CustomerStatus = CustomerStatus.WALKIN

    def as_registered(self) -> "CustomerProfile":
        """
        A registered variant shall be returned, leaving the original intact.
        """
        return replace(self, status=CustomerStatus.REGISTERED)

    @property
    def is_registered(self) -> bool:
        """
        Registration state shall be exposed as a convenience predicate.
        """
        return self.status is CustomerStatus.REGISTERED

    def display_label(self) -> str:
        """
        A compact label for console listings shall be produced.
        """
        return f"{self.name} ({self.contact}) - {self.status.value}"
