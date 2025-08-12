from __future__ import annotations

from typing import Dict, Iterable, List, Optional

from eddtech.domain.entities import (
    Admin,
    Customer,
    Equipment,
    Job,
    Part,
    Supplier,
    Technician,
    User,
)
from eddtech.domain.exceptions import NotFoundError, ValidationError
from eddtech.domain.value_objects import JobStatus


# -------------------------------
# User repository (Admin/Tech/Customer)
# -------------------------------

class UserRepo:
    """
    An in-memory repository shall store users and expose convenient lookups.
    """

    def __init__(self) -> None:
        self._items: Dict[int, User] = {}
        self._by_username: Dict[str, int] = {}

    def add(self, user: User) -> int:
        """
        A user shall be added with unique username and positive id.
        """
        if user.id <= 0:
            raise ValidationError("User id shall be a positive integer.")
        key = user.username.strip().lower()
        if not key:
            raise ValidationError("Username shall not be empty.")
        if key in self._by_username:
            raise ValidationError(f"Username already exists: {user.username}")
        self._items[user.id] = user
        self._by_username[key] = user.id
        return user.id

    def get(self, user_id: int) -> User:
        """
        A user shall be fetched by id or NotFoundError shall be raised.
        """
        try:
            return self._items[user_id]
        except KeyError as e:
            raise NotFoundError(f"User not found: id={user_id}") from e

    def get_by_username(self, username: str) -> User:
        """
        A user shall be fetched by username or NotFoundError shall be raised.
        """
        key = username.strip().lower()
        try:
            uid = self._by_username[key]
        except KeyError as e:
            raise NotFoundError(f"User not found: username={username!r}") from e
        return self._items[uid]

    def exists_username(self, username: str) -> bool:
        """
        Username existence shall be reported.
        """
        return username.strip().lower() in self._by_username

    def update(self, user: User) -> None:
        """
        An existing user shall be replaced.
        """
        if user.id not in self._items:
            raise NotFoundError(f"User not found: id={user.id}")
        self._items[user.id] = user

    def remove(self, user_id: int) -> None:
        """
        A user shall be removed by id.
        """
        user = self.get(user_id)
        self._items.pop(user_id, None)
        self._by_username.pop(user.username.strip().lower(), None)

    # ---- views ----

    def list_all(self) -> List[User]:
        return list(self._items.values())

    def list_admins(self) -> List[Admin]:
        return [u for u in self._items.values() if isinstance(u, Admin)]

    def list_technicians(self) -> List[Technician]:
        return [u for u in self._items.values() if isinstance(u, Technician)]

    def list_customers(self) -> List[Customer]:
        return [u for u in self._items.values() if isinstance(u, Customer)]


# -------------------------------
# Equipment repository
# -------------------------------

class EquipmentRepo:
    """
    An in-memory repository shall store equipment items and expose owner-based lookups.
    """

    def __init__(self) -> None:
        self._items: Dict[int, Equipment] = {}

    def add(self, equipment: Equipment) -> int:
        if equipment.id <= 0:
            raise ValidationError("Equipment id shall be a positive integer.")
        self._items[equipment.id] = equipment
        return equipment.id

    def get(self, equipment_id: int) -> Equipment:
        try:
            return self._items[equipment_id]
        except KeyError as e:
            raise NotFoundError(f"Equipment not found: id={equipment_id}") from e

    def update(self, equipment: Equipment) -> None:
        if equipment.id not in self._items:
            raise NotFoundError(f"Equipment not found: id={equipment.id}")
        self._items[equipment.id] = equipment

    def remove(self, equipment_id: int) -> None:
        if equipment_id not in self._items:
            raise NotFoundError(f"Equipment not found: id={equipment_id}")
        del self._items[equipment_id]

    # ---- views ----

    def list_all(self) -> List[Equipment]:
        return list(self._items.values())

    def list_by_owner(self, owner_id: int) -> List[Equipment]:
        return [e for e in self._items.values() if e.owner_id == owner_id]


# -------------------------------
# Job repository
# -------------------------------

class JobRepo:
    """
    An in-memory repository shall store jobs and expose status/actor-based queries.
    """

    def __init__(self) -> None:
        self._items: Dict[int, Job] = {}

    def add(self, job: Job) -> int:
        if job.id <= 0:
            raise ValidationError("Job id shall be a positive integer.")
        self._items[job.id] = job
        return job.id

    def get(self, job_id: int) -> Job:
        try:
            return self._items[job_id]
        except KeyError as e:
            raise NotFoundError(f"Job not found: id={job_id}") from e

    def update(self, job: Job) -> None:
        if job.id not in self._items:
            raise NotFoundError(f"Job not found: id={job.id}")
        self._items[job.id] = job

    def remove(self, job_id: int) -> None:
        if job_id not in self._items:
            raise NotFoundError(f"Job not found: id={job_id}")
        del self._items[job_id]

    # ---- views ----

    def list_all(self) -> List[Job]:
        return list(self._items.values())

    def list_by_status(self, status: JobStatus) -> List[Job]:
        return [j for j in self._items.values() if j.status == status]

    def list_by_technician(self, technician_id: int) -> List[Job]:
        return [j for j in self._items.values() if j.technician_id == technician_id]

    def list_by_customer(self, customer_id: int) -> List[Job]:
        return [j for j in self._items.values() if j.customer_id == customer_id]


# -------------------------------
# Supplier repository
# -------------------------------

class SupplierRepo:
    """
    An in-memory repository shall store suppliers.
    """

    def __init__(self) -> None:
        self._items: Dict[int, Supplier] = {}

    def add(self, supplier: Supplier) -> int:
        if supplier.id <= 0:
            raise ValidationError("Supplier id shall be a positive integer.")
        self._items[supplier.id] = supplier
        return supplier.id

    def get(self, supplier_id: int) -> Supplier:
        try:
            return self._items[supplier_id]
        except KeyError as e:
            raise NotFoundError(f"Supplier not found: id={supplier_id}") from e

    def update(self, supplier: Supplier) -> None:
        if supplier.id not in self._items:
            raise NotFoundError(f"Supplier not found: id={supplier.id}")
        self._items[supplier.id] = supplier

    def remove(self, supplier_id: int) -> None:
        if supplier_id not in self._items:
            raise NotFoundError(f"Supplier not found: id={supplier_id}")
        del self._items[supplier_id]

    def list_all(self) -> List[Supplier]:
        return list(self._items.values())


# -------------------------------
# Part repository
# -------------------------------

class PartRepo:
    """
    An in-memory repository shall store parts keyed by code, which must be unique.
    """

    def __init__(self) -> None:
        self._items: Dict[str, Part] = {}

    def add(self, part: Part) -> str:
        code = part.code.strip().upper()
        if not code:
            raise ValidationError("Part code shall not be empty.")
        if code in self._items:
            raise ValidationError(f"Part code already exists: {part.code}")
        self._items[code] = part
        return part.code

    def get_by_code(self, code: str) -> Part:
        key = code.strip().upper()
        try:
            return self._items[key]
        except KeyError as e:
            raise NotFoundError(f"Part not found: code={code!r}") from e

    def remove_by_code(self, code: str) -> None:
        key = code.strip().upper()
        if key not in self._items:
            raise NotFoundError(f"Part not found: code={code!r}")
        del self._items[key]

    def update(self, part: Part) -> None:
        key = part.code.strip().upper()
        if key not in self._items:
            raise NotFoundError(f"Part not found: code={part.code!r}")
        self._items[key] = part

    # ---- views ----

    def list_all(self) -> List[Part]:
        return list(self._items.values())

    def list_by_supplier(self, supplier_id: int) -> List[Part]:
        return [p for p in self._items.values() if p.supplier_id == supplier_id]
