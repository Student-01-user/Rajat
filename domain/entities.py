from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Set

from .exceptions import (
    AuthorizationError,
    BusinessRuleError,
    ValidationError,
)
from .value_objects import CustomerProfile, CustomerStatus, JobStatus


# ----------------------------
# Users
# ----------------------------

@dataclass
class User:
    """
    A base user entity shall be represented. 
    Credentials shall be stored in-memory for the prototype.
    """
    id: int
    username: str
    password: str
    role: str  # "ADMIN" | "TECHNICIAN" | "CUSTOMER"

    def is_admin(self) -> bool:
        """Admin role shall be identified."""
        return self.role.upper() == "ADMIN"

    def is_technician(self) -> bool:
        """Technician role shall be identified."""
        return self.role.upper() == "TECHNICIAN"

    def is_customer(self) -> bool:
        """Customer role shall be identified."""
        return self.role.upper() == "CUSTOMER"


@dataclass
class Admin(User):
    """
    An Admin user shall be modelled as a specialised User.
    """
    role: str = "ADMIN"


@dataclass
class Technician(User):
    """
    A Technician user shall be modelled with an additional skill set.
    """
    skills: Set[str] = field(default_factory=set)
    role: str = "TECHNICIAN"


@dataclass
class Customer(User):
    """
    A Customer user shall be modelled with a profile and a flagged state.
    """
    profile: CustomerProfile = field(default_factory=lambda: CustomerProfile(0, "", "", CustomerStatus.WALKIN))
    flagged: bool = False
    role: str = "CUSTOMER"

    @property
    def is_registered(self) -> bool:
        """Registration state shall be exposed via the embedded profile."""
        return self.profile.is_registered


# ----------------------------
# Inventory & Parts
# ----------------------------

@dataclass
class Part:
    """
    A spare part shall be represented.
    The 'code' shall act as an external identifier within supplier catalogues.
    """
    code: str
    name: str
    unit_cost: float
    supplier_id: int

    def __post_init__(self) -> None:
        if not self.code.strip():
            raise ValidationError("Part code shall not be empty.")
        if self.unit_cost < 0:
            raise ValidationError("Part unit_cost shall be non-negative.")


@dataclass
class Supplier:
    """
    A supplier entity shall aggregate parts by composition.
    """
    id: int
    name: str
    location: str
    parts: List[Part] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationError("Supplier name shall not be empty.")
        if not self.location.strip():
            raise ValidationError("Supplier location shall not be empty.")


# ----------------------------
# Equipment & Repair Tasks
# ----------------------------

@dataclass
class Equipment:
    """
    An equipment item shall be linked to a customer as owner.
    """
    id: int
    type: str
    brand: str
    serial: str
    issue: str
    owner_id: int

    def __post_init__(self) -> None:
        if not self.type.strip():
            raise ValidationError("Equipment type shall not be empty.")
        if not self.brand.strip():
            raise ValidationError("Equipment brand shall not be empty.")
        if not self.serial.strip():
            raise ValidationError("Equipment serial shall not be empty.")
        if not self.issue.strip():
            raise ValidationError("Equipment issue description shall not be empty.")


@dataclass
class RepairTask:
    """
    A repair task shall capture labour and optional part reference.
    Part pricing shall be resolved by services during costing.
    """
    id: int
    description: str
    hours: float
    labour_rate: float
    part_code: Optional[str] = None  # optional link to Part.code

    def __post_init__(self) -> None:
        if not self.description.strip():
            raise ValidationError("Repair task description shall not be empty.")
        if self.hours <= 0:
            raise ValidationError("Repair task hours shall be positive.")
        if self.labour_rate <= 0:
            raise ValidationError("Repair task labour_rate shall be positive.")

    @property
    def labour_cost(self) -> float:
        """Labour-only subtotal shall be provided."""
        return self.hours * self.labour_rate


# ----------------------------
# Jobs
# ----------------------------

@dataclass
class Job:
    """
    A repair job aggregate shall coordinate tasks and status.
    Payment state shall be tracked to gate dispatch.
    """
    id: int
    equipment_id: int
    customer_id: int
    technician_id: Optional[int] = None
    tasks: List[RepairTask] = field(default_factory=list)
    status: JobStatus = JobStatus.CREATED
    total: float = 0.0
    paid_in_full: bool = False

    # ---- lifecycle guards ----

    def attach_technician(self, technician_id: int) -> None:
        """
        A technician assignment shall be applied or updated.
        """
        if technician_id <= 0:
            raise ValidationError("Technician id shall be a positive integer.")
        self.technician_id = technician_id

    def add_task(self, task: RepairTask) -> None:
        """
        A task shall be added only while the job is not dispatched.
        """
        if self.status == JobStatus.DISPATCHED:
            raise BusinessRuleError("Task addition shall be blocked after dispatch.")
        self.tasks.append(task)

    def guard_assessor(self, actor_technician_id: int) -> None:
        """
        The assessor shall be validated against the assigned technician.
        """
        if self.technician_id is None:
            raise AuthorizationError("No technician has been assigned to this job.")
        if actor_technician_id != self.technician_id:
            raise AuthorizationError("Only the assigned technician shall assess this job.")

    def mark_assessed(self, actor_technician_id: int) -> None:
        """
        The job shall be marked as assessed by the assigned technician and only if tasks exist.
        """
        self.guard_assessor(actor_technician_id)
        if not self.tasks:
            raise BusinessRuleError("Assessment shall require at least one task.")
        self.status = JobStatus.ASSESSED

    def mark_costed(self, total: float) -> None:
        """
        The job shall move to COSTED when assessed; total shall be non-negative.
        """
        if self.status != JobStatus.ASSESSED:
            raise BusinessRuleError("Costing shall be performed only after assessment.")
        if total < 0:
            raise ValidationError("Total cost shall be non-negative.")
        self.total = total
        self.status = JobStatus.COSTED

    def mark_ready(self) -> None:
        """
        The job shall move to READY only from COSTED.
        """
        if self.status != JobStatus.COSTED:
            raise BusinessRuleError("Ready-for-collection shall require COSTED state.")
        self.status = JobStatus.READY

    def mark_dispatched(self) -> None:
        """
        The job shall be dispatched only from READY and when full payment has been made.
        """
        if self.status != JobStatus.READY:
            raise BusinessRuleError("Dispatch shall require READY state.")
        if not self.paid_in_full:
            raise BusinessRuleError("Dispatch shall require payment in full.")
        self.status = JobStatus.DISPATCHED

    # ---- payment flags ----

    def set_paid_in_full(self, paid: bool = True) -> None:
        """
        Payment state shall be toggled by the billing service.
        """
        self.paid_in_full = bool(paid)
