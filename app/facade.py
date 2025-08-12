# eddtech/app/facade.py
from __future__ import annotations

from typing import Iterable, List, Optional

from eddtech.domain.entities import (
    Customer,
    Equipment,
    Job,
    Part,
    Supplier,
    Technician,
    User,
)
from eddtech.domain.exceptions import ValidationError
from eddtech.domain.factories import EntityFactory
from eddtech.domain.value_objects import JobStatus
from eddtech.infra.repositories import (
    EquipmentRepo,
    JobRepo,
    PartRepo,
    SupplierRepo,
    UserRepo,
)
from eddtech.services.auth_service import AuthService
from eddtech.services.billing_service import BillingService
from eddtech.services.customer_service import CustomerService
from eddtech.services.job_service import JobService
from eddtech.services.notification_service import NotificationService
from eddtech.services.payment import PaymentStrategy
from eddtech.services.supplier_service import SupplierService
from eddtech.services.technician_service import TechnicianService


class SystemFacade:
    """
    A structural facade shall orchestrate application services and repositories.
    Console controllers shall invoke these coarse-grained operations.
    """

    def __init__(
        self,
        *,
        users: UserRepo,
        equipment: EquipmentRepo,
        jobs: JobRepo,
        suppliers: SupplierRepo,
        parts: PartRepo,
        notifications: NotificationService,
    ) -> None:
        # repositories
        self._users = users
        self._equipment = equipment
        self._jobs = jobs
        self._suppliers = suppliers
        self._parts = parts
        self._notifications = notifications

        # services
        self.auth = AuthService(self._users)
        self.customer = CustomerService(self._users, self._equipment, self._notifications)
        self.technician = TechnicianService(self._users, self._jobs)
        self.job = JobService(self._users, self._equipment, self._jobs, self._notifications)
        self.billing = BillingService(self._jobs, self._parts)
        self.supplier = SupplierService(self._suppliers, self._parts)

    # ---------------------------
    # Exposed repositories (read-only access for snapshots)
    # ---------------------------

    @property
    def repos(self):
        """
        A simple namespace of repositories shall be provided for snapshotters.
        """
        class _R:
            users: UserRepo
            equipment: EquipmentRepo
            jobs: JobRepo
            suppliers: SupplierRepo
            parts: PartRepo

        r = _R()
        r.users = self._users
        r.equipment = self._equipment
        r.jobs = self._jobs
        r.suppliers = self._suppliers
        r.parts = self._parts
        return r

    # ---------------------------
    # Admin-only conveniences
    # ---------------------------

    def admin_add_technician(self, *, username: str, password: str, skills: Optional[Iterable[str]] = None) -> Technician:
        """
        A technician shall be created by admin action only.
        """
        if self._users.exists_username(username):
            raise ValidationError(f"Username already exists: {username}")
        tech = EntityFactory.create_technician(username=username, password=password, skills=skills)
        self._users.add(tech)
        return tech

    def admin_register_walkin(self, *, name: str, contact: str, username: str, password: str) -> Customer:
        """
        A walk-in customer shall be registered by admin (status WalkIn).
        """
        return self.customer.register_walkin(name=name, contact=contact, username=username, password=password)

    def admin_book_equipment_for_customer(self, customer_id: int, *, type: str, brand: str, serial: str, issue: str) -> Equipment:
        """
        A booking shall be created for any customer (walk-in allowed).
        """
        return self.customer.book_equipment_admin(customer_id, type=type, brand=brand, serial=serial, issue=issue)

    # ---------------------------
    # Authentication
    # ---------------------------

    def login(self, username: str, password: str) -> User:
        """
        A user shall be authenticated and returned.
        """
        return self.auth.login(username, password)

    # ---------------------------
    # Customers & registration
    # ---------------------------

    def register_customer(self, *, name: str, contact: str, username: str, password: str) -> Customer:
        """
        A customer shall self-register; an automatic subscriber shall be attached.
        """
        cust = self.customer.register(name=name, contact=contact, username=username, password=password, as_registered=True)
        return cust

    def upgrade_walkin(self, customer_id: int) -> Customer:
        """
        A walk-in customer shall be upgraded to registered.
        """
        return self.customer.upgrade(customer_id)

    def set_customer_flag(self, customer_id: int, flagged: bool) -> Customer:
        """
        A customer's flagged state shall be toggled.
        """
        return self.customer.set_flagged(customer_id, flagged)

    # ---------------------------
    # Equipment booking
    # ---------------------------

    def book_equipment(self, customer_id: int, *, type: str, brand: str, serial: str, issue: str) -> Equipment:
        """
        A registered customer shall book equipment for repair.
        """
        return self.customer.book_equipment(customer_id, type=type, brand=brand, serial=serial, issue=issue)

    def technician_book_equipment_for_customer(self, customer_id: int, *, type: str, brand: str, serial: str, issue: str) -> Equipment:
        """
        A technician shall book equipment for a registered customer (walk-ins blocked).
        """
        return self.customer.book_equipment(customer_id, type=type, brand=brand, serial=serial, issue=issue)

    # ---------------------------
    # Jobs & tasks
    # ---------------------------

    def create_job(self, *, customer_id: int, equipment_id: int, technician_id: Optional[int] = None) -> Job:
        """
        A job shall be created for the customer's equipment with optional technician assignment.
        """
        return self.job.create_job(customer_id, equipment_id, technician_id)

    def attach_technician(self, job_id: int, technician_id: int) -> Job:
        """
        A technician shall be attached or replaced for a job.
        """
        return self.job.attach_technician(job_id, technician_id)

    def add_task(
        self,
        job_id: int,
        *,
        description: str,
        hours: float,
        labour_rate: float,
        part_code: Optional[str] = None,
    ):
        """
        A repair task shall be added to the job.
        """
        return self.job.add_task(job_id, description=description, hours=hours, labour_rate=labour_rate, part_code=part_code)

    def mark_assessed(self, job_id: int, *, technician_id: int) -> Job:
        """
        A job shall be marked ASSESSED by its assigned technician.
        """
        return self.job.mark_assessed(job_id, technician_id=technician_id)

    def cost_and_mark_costed(self, job_id: int) -> Job:
        """
        A job total shall be computed and the job shall be marked COSTED.
        """
        total = self.billing.compute_total(job_id)
        return self.job.mark_costed(job_id, total=total)

    def mark_ready(self, job_id: int) -> Job:
        """
        A job shall be marked READY and a notification shall be sent to the customer.
        """
        return self.job.mark_ready(job_id)

    def pay(self, job_id: int, strategy: PaymentStrategy) -> Job:
        """
        A payment strategy shall be applied to a job.
        """
        return self.billing.pay(job_id, strategy)

    def dispatch(self, job_id: int) -> Job:
        """
        A job shall be dispatched if paid in full and READY.
        """
        return self.job.dispatch(job_id)

    # ---------------------------
    # Supplier & part management
    # ---------------------------

    def add_supplier(self, *, name: str, location: str) -> Supplier:
        """
        A supplier shall be added.
        """
        return self.supplier.add_supplier(name=name, location=location)

    def remove_supplier(self, supplier_id: int) -> None:
        """
        A supplier shall be removed alongside its parts.
        """
        self.supplier.remove_supplier(supplier_id)

    def list_suppliers(self) -> List[Supplier]:
        """
        All suppliers shall be listed.
        """
        return self.supplier.list_suppliers()

    def add_part(self, supplier_id: int, *, name: str, unit_cost: float, code: Optional[str] = None) -> Part:
        """
        A part shall be added to a supplier.
        """
        return self.supplier.add_part(supplier_id, name=name, unit_cost=unit_cost, code=code)

    def remove_part(self, code: str) -> None:
        """
        A part shall be removed by code.
        """
        self.supplier.remove_part(code)

    def list_parts(self) -> List[Part]:
        """
        All parts shall be listed.
        """
        return self.supplier.list_parts()

    def list_parts_by_supplier(self, supplier_id: int) -> List[Part]:
        """
        Parts for a supplier shall be listed.
        """
        return self.supplier.list_parts_by_supplier(supplier_id)

    # ---------------------------
    # Listings (snapshots support)
    # ---------------------------

    def jobs_by_status(self, status: JobStatus) -> List[Job]:
        """
        Jobs by status shall be provided.
        """
        return self.job.list_jobs_by_status(status)

    def jobs_for_customer(self, customer_id: int) -> List[Job]:
        """
        Jobs for a customer shall be provided.
        """
        return self.job.list_jobs_by_customer(customer_id)

    def jobs_for_technician(self, technician_id: int) -> List[Job]:
        """
        Jobs for a technician shall be provided.
        """
        return self.job.list_jobs_by_technician(technician_id)

    def equipment_for_customer(self, customer_id: int) -> List[Equipment]:
        """
        Equipment for a customer shall be provided.
        """
        return self._equipment.list_by_owner(customer_id)

    def list_customers(self) -> List[Customer]:
        """
        All customers shall be listed.
        """
        from eddtech.domain.entities import Customer as _Cust
        return [u for u in self._users.list_all() if isinstance(u, _Cust)]

    def list_technicians(self) -> List[Technician]:
        """
        All technicians shall be listed.
        """
        from eddtech.domain.entities import Technician as _Tech
        return [u for u in self._users.list_all() if isinstance(u, _Tech)]

    def list_users(self) -> List[User]:
        """
        All users shall be listed.
        """
        return self._users.list_all()

    # ---------------------------
    # Promotions / Broadcasts
    # ---------------------------

    def broadcast_promotion(self, message: str) -> int:
        """
        A promotion message shall be broadcast to all registered customers.
        Returns the count of recipients.
        """
        from eddtech.domain.entities import Customer as _Cust
        count = 0
        for u in self._users.list_all():
            if isinstance(u, _Cust) and u.profile.is_registered:
                self._notifications.publish(
                    customer_id=u.id,
                    event_type="PROMO",
                    message=message,
                )
                count += 1
        return count
