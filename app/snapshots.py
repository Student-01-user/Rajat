from __future__ import annotations

from typing import Optional

from eddtech.app.formatters import (
    customers_table,
    equipment_table,
    job_header,
    jobs_table,
    notifications_table,
    parts_table,
    suppliers_table,
    tasks_table,
    technicians_table,
    users_table,
)
from eddtech.domain.value_objects import JobStatus
from eddtech.services.notification_service import NotificationService


def _print(block: str) -> None:  # pragma: no cover (I/O)
    """
    A small wrapper for printing snapshot blocks shall be provided.
    """
    print(block, flush=True)


# ---------------------------
# Users / Roles
# ---------------------------

def snapshot_users(facade) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of all users shall be printed.
    """
    _print(users_table(facade.list_users(), title="Users (All)"))


def snapshot_customers(facade) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of all customers shall be printed.
    """
    _print(customers_table(facade.list_customers(), title="Customers"))


def snapshot_technicians(facade) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of all technicians shall be printed.
    """
    _print(technicians_table(facade.list_technicians(), title="Technicians"))


# ---------------------------
# Equipment
# ---------------------------

def snapshot_equipment_for_customer(facade, customer_id: int) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of a customer's equipment shall be printed.
    """
    items = facade.equipment_for_customer(customer_id)
    _print(equipment_table(items, title=f"Equipment for Customer #{customer_id}"))


# ---------------------------
# Jobs
# ---------------------------

def snapshot_jobs_all(facade) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of all jobs shall be printed.
    """
    items = facade.repos.jobs.list_all()
    _print(jobs_table(items, title="Jobs (All)"))


def snapshot_jobs_by_status(facade, status: JobStatus) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of jobs filtered by status shall be printed.
    """
    items = facade.jobs_by_status(status)
    _print(jobs_table(items, title=f"Jobs ({status.value})"))


def snapshot_jobs_for_customer(facade, customer_id: int) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of jobs for a customer shall be printed.
    """
    items = facade.jobs_for_customer(customer_id)
    _print(jobs_table(items, title=f"Jobs for Customer #{customer_id}"))


def snapshot_jobs_for_technician(facade, technician_id: int) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of jobs for a technician shall be printed.
    """
    items = facade.jobs_for_technician(technician_id)
    _print(jobs_table(items, title=f"Jobs for Technician #{technician_id}"))


def snapshot_job_detail_with_tasks(facade, job_id: int) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of a single job header and its tasks shall be printed.
    """
    job = facade.repos.jobs.get(job_id)
    _print(job_header(job, title=f"Job #{job_id}"))
    _print(tasks_table(job.tasks, title=f"Repair Tasks for Job #{job_id}"))


# ---------------------------
# Suppliers & Parts
# ---------------------------

def snapshot_suppliers(facade) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of suppliers shall be printed.
    """
    items = facade.list_suppliers()
    _print(suppliers_table(items, title="Suppliers"))


def snapshot_parts(facade, supplier_id: Optional[int] = None) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of parts shall be printed (optionally scoped to a supplier).
    """
    if supplier_id is None:
        items = facade.list_parts()
        _print(parts_table(items, title="Parts (All)"))
    else:
        items = facade.list_parts_by_supplier(supplier_id)
        _print(parts_table(items, title=f"Parts for Supplier #{supplier_id}"))


# ---------------------------
# Notifications
# ---------------------------

def snapshot_notifications_for_customer(facade, customer_id: int) -> None:  # pragma: no cover (I/O)
    """
    A snapshot of a customer's notifications shall be printed.
    """
    # NotificationService stores typed records; facade does not expose store directly.
    # The formatter shall accept dataclass-like objects.
    service: NotificationService = facade._notifications  # intended internal access for snapshot only
    records = service.list_notifications(customer_id)
    _print(notifications_table(records, title=f"Notifications for Customer #{customer_id}"))
