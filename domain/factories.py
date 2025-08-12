from __future__ import annotations

from typing import Iterable, Optional, Set

from .entities import (
    Admin,
    Customer,
    Equipment,
    Job,
    Part,
    RepairTask,
    Supplier,
    Technician,
)
from .value_objects import CustomerProfile, CustomerStatus
from .exceptions import ValidationError


class EntityFactory:
    """
    A simple factory shall generate IDs and construct domain entities.
    Counters shall be process-local and adequate for the in-memory prototype.
    """

    _user_id_seq: int = 0
    _profile_id_seq: int = 0
    _equipment_id_seq: int = 0
    _job_id_seq: int = 0
    _task_id_seq: int = 0
    _supplier_id_seq: int = 0
    _part_code_seq: int = 0  # used only when a part code is not provided

    # -----------------
    # Users & Profiles
    # -----------------

    @classmethod
    def _next_user_id(cls) -> int:
        cls._user_id_seq += 1
        return cls._user_id_seq

    @classmethod
    def _next_profile_id(cls) -> int:
        cls._profile_id_seq += 1
        return cls._profile_id_seq

    @classmethod
    def create_admin(cls, username: str, password: str) -> Admin:
        """
        An Admin shall be created with a generated id.
        """
        if not username or not password:
            raise ValidationError("Admin username and password shall be provided.")
        return Admin(id=cls._next_user_id(), username=username, password=password)

    @classmethod
    def create_technician(cls, username: str, password: str, skills: Optional[Iterable[str]] = None) -> Technician:
        """
        A Technician shall be created; skills shall be normalised to a set.
        """
        if not username or not password:
            raise ValidationError("Technician username and password shall be provided.")
        skill_set: Set[str] = set(s.strip() for s in (skills or []) if str(s).strip())
        return Technician(id=cls._next_user_id(), username=username, password=password, skills=skill_set)

    @classmethod
    def create_customer_profile(cls, name: str, contact: str, *, registered: bool = False) -> CustomerProfile:
        """
        A CustomerProfile shall be created with WalkIn or Registered status.
        """
        if not name.strip():
            raise ValidationError("Customer name shall not be empty.")
        if not contact.strip():
            raise ValidationError("Customer contact shall not be empty.")
        status = CustomerStatus.REGISTERED if registered else CustomerStatus.WALKIN
        return CustomerProfile(id=cls._next_profile_id(), name=name.strip(), contact=contact.strip(), status=status)

    @classmethod
    def create_customer(cls, username: str, password: str, profile: CustomerProfile) -> Customer:
        """
        A Customer shall be created with an existing profile.
        """
        if not username or not password:
            raise ValidationError("Customer username and password shall be provided.")
        return Customer(id=cls._next_user_id(), username=username, password=password, profile=profile)

    # -----------
    # Inventory
    # -----------

    @classmethod
    def _next_equipment_id(cls) -> int:
        cls._equipment_id_seq += 1
        return cls._equipment_id_seq

    @classmethod
    def create_equipment(cls, owner_id: int, *, type: str, brand: str, serial: str, issue: str) -> Equipment:
        """
        An Equipment entity shall be created and linked to its owner.
        """
        return Equipment(
            id=cls._next_equipment_id(),
            type=type,
            brand=brand,
            serial=serial,
            issue=issue,
            owner_id=owner_id,
        )

    # ---- Suppliers & Parts ----

    @classmethod
    def _next_supplier_id(cls) -> int:
        cls._supplier_id_seq += 1
        return cls._supplier_id_seq

    @classmethod
    def create_supplier(cls, name: str, location: str) -> Supplier:
        """
        A Supplier shall be created without parts initially.
        """
        return Supplier(id=cls._next_supplier_id(), name=name, location=location)

    @classmethod
    def _next_part_code(cls) -> str:
        cls._part_code_seq += 1
        return f"PART-{cls._part_code_seq:04d}"

    @classmethod
    def create_part(cls, supplier_id: int, *, name: str, unit_cost: float, code: Optional[str] = None) -> Part:
        """
        A Part shall be created; a code shall be auto-generated if not provided.
        """
        part_code = code.strip() if code and code.strip() else cls._next_part_code()
        return Part(code=part_code, name=name, unit_cost=unit_cost, supplier_id=supplier_id)

    # -----------
    # Jobs/Tasks
    # -----------

    @classmethod
    def _next_job_id(cls) -> int:
        cls._job_id_seq += 1
        return cls._job_id_seq

    @classmethod
    def _next_task_id(cls) -> int:
        cls._task_id_seq += 1
        return cls._task_id_seq

    @classmethod
    def create_job(cls, customer_id: int, equipment_id: int, technician_id: Optional[int] = None) -> Job:
        """
        A Job shall be created with optional technician assignment.
        """
        return Job(id=cls._next_job_id(), equipment_id=equipment_id, customer_id=customer_id, technician_id=technician_id)

    @classmethod
    def create_repair_task(
        cls,
        *,
        description: str,
        hours: float,
        labour_rate: float,
        part_code: Optional[str] = None,
    ) -> RepairTask:
        """
        A RepairTask shall be created with an optional part reference.
        """
        return RepairTask(
            id=cls._next_task_id(),
            description=description,
            hours=hours,
            labour_rate=labour_rate,
            part_code=part_code,
        )
