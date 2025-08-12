# eddtech/app/controllers.py
from __future__ import annotations
from eddtech.services.payment import FullPaymentStrategy, OutstandingPaymentStrategy
from eddtech.domain.exceptions import ValidationError
from typing import Iterable, Optional

from eddtech.app import snapshots as shot
from eddtech.app.validators import (
    ensure_non_empty,
    ensure_positive_float,
    ensure_positive_int,
    normalize_username,
    parse_csv_set,
    validate_equipment_payload,
    validate_task_payload,
)
from eddtech.domain.entities import Customer, Equipment, Job, RepairTask, Supplier, Technician
from eddtech.domain.value_objects import JobStatus
from eddtech.services.payment import strategy_from_mode
from eddtech.app.facade import SystemFacade


# ---------------------------
# Admin-only controllers
# ---------------------------

def admin_add_technician_ctrl(facade: SystemFacade, *, username: str, password: str, skills_csv: str = "") -> Technician:
    """
    A technician creation shall be performed by admin; a snapshot shall be printed.
    """
    uname = normalize_username(username)
    pwd = ensure_non_empty("Password", password)
    skills = parse_csv_set(skills_csv)
    tech = facade.admin_add_technician(username=uname, password=pwd, skills=skills)
    shot.snapshot_technicians(facade)
    return tech


def admin_register_walkin_ctrl(
    facade: SystemFacade, *, name: str, contact: str, username: str, password: str
) -> Customer:
    """
    A walk-in registration shall be performed by admin; a customers snapshot shall be printed.
    """
    nm = ensure_non_empty("Name", name)
    ct = ensure_non_empty("Contact", contact)
    uname = normalize_username(username)
    pwd = ensure_non_empty("Password", password)
    cust = facade.admin_register_walkin(name=nm, contact=ct, username=uname, password=pwd)
    shot.snapshot_customers(facade)
    return cust


def admin_upgrade_walkin_ctrl(facade: SystemFacade, *, customer_id: int) -> Customer:
    """
    A walk-in customer shall be upgraded to registered; a customers snapshot shall be printed.
    """
    cust = facade.upgrade_walkin(customer_id)
    shot.snapshot_customers(facade)
    return cust


def admin_book_equipment_for_customer_ctrl(
    facade: SystemFacade,
    *,
    customer_id: int,
    type: str,
    brand: str,
    serial: str,
    issue: str,
) -> Equipment:
    """
    An equipment booking on behalf of a customer (walk-in allowed) shall be performed; a snapshot shall be printed.
    """
    tp, br, sr, is_ = validate_equipment_payload(type=type, brand=brand, serial=serial, issue=issue)
    eq = facade.admin_book_equipment_for_customer(customer_id, type=tp, brand=br, serial=sr, issue=is_)
    shot.snapshot_equipment_for_customer(facade, customer_id)
    return eq


def admin_create_job_ctrl(
    facade: SystemFacade, *, customer_id: int, equipment_id: int, technician_id: Optional[int] = None
) -> Job:
    """
    A job creation shall be performed; a snapshot of CREATED jobs shall be printed.
    """
    job = facade.create_job(customer_id=customer_id, equipment_id=equipment_id, technician_id=technician_id)
    shot.snapshot_jobs_by_status(facade, JobStatus.CREATED)
    return job


def admin_attach_technician_ctrl(facade: SystemFacade, *, job_id: int, technician_id: int) -> Job:
    """
    A technician attachment shall be performed; a job detail snapshot shall be printed.
    """
    job = facade.attach_technician(job_id, technician_id)
    shot.snapshot_job_detail_with_tasks(facade, job.id)
    return job


def admin_cost_ctrl(facade: SystemFacade, *, job_id: int) -> Job:
    """
    A costing shall be performed; COSTED jobs shall be printed.
    """
    job = facade.cost_and_mark_costed(job_id)
    shot.snapshot_job_detail_with_tasks(facade, job.id)
    shot.snapshot_jobs_by_status(facade, JobStatus.COSTED)
    return job


def admin_mark_ready_ctrl(facade: SystemFacade, *, job_id: int) -> Job:
    """
    A ready-for-collection state shall be applied; READY jobs and notification shall be printed.
    """
    job = facade.mark_ready(job_id)
    shot.snapshot_job_detail_with_tasks(facade, job.id)
    shot.snapshot_jobs_by_status(facade, JobStatus.READY)
    shot.snapshot_notifications_for_customer(facade, job.customer_id)
    return job


def admin_pay_ctrl(facade: SystemFacade, *, job_id: int, mode: str, tendered: Optional[float] = None) -> Job:
    """
    A payment strategy shall be applied; job detail shall be printed.
    """
    strat = strategy_from_mode(mode, tendered=tendered)
    job = facade.pay(job_id, strat)
    shot.snapshot_job_detail_with_tasks(facade, job.id)
    return job


def admin_dispatch_ctrl(facade: SystemFacade, *, job_id: int) -> Job:
    """
    A dispatch shall be performed; DISPATCHED jobs shall be printed.
    """
    job = facade.dispatch(job_id)
    shot.snapshot_job_detail_with_tasks(facade, job.id)
    shot.snapshot_jobs_by_status(facade, JobStatus.DISPATCHED)
    return job


def admin_flag_customer_ctrl(facade: SystemFacade, *, customer_id: int, flagged: bool = True) -> Customer:
    """
    A customer flag shall be toggled; customers snapshot shall be printed.
    """
    cust = facade.set_customer_flag(customer_id, flagged)
    shot.snapshot_customers(facade)
    return cust


def admin_broadcast_promo_ctrl(facade: SystemFacade, *, message: str) -> int:
    """
    A promotion message shall be broadcast to all registered customers; notifications per customer shall be printed.
    """
    msg = ensure_non_empty("Promotion message", message)
    count = facade.broadcast_promotion(msg)
    # print notifications for all registered customers
    for c in facade.list_customers():
        if c.profile.is_registered:
            shot.snapshot_notifications_for_customer(facade, c.id)
    return count


# ---------------------------
# Customer controllers
# ---------------------------

def register_customer_ctrl(
    facade: SystemFacade, *, name: str, contact: str, username: str, password: str
) -> Customer:
    """
    A customer self-registration shall be performed; customers snapshot shall be printed.
    """
    nm = ensure_non_empty("Name", name)
    ct = ensure_non_empty("Contact", contact)
    uname = normalize_username(username)
    pwd = ensure_non_empty("Password", password)
    cust = facade.register_customer(name=nm, contact=ct, username=uname, password=pwd)
    shot.snapshot_customers(facade)
    return cust


def book_equipment_ctrl(
    facade: SystemFacade,
    *,
    customer_id: int,
    type: str,
    brand: str,
    serial: str,
    issue: str,
) -> Equipment:
    """
    An equipment booking shall be performed; customer's equipment snapshot shall be printed.
    """
    tp, br, sr, is_ = validate_equipment_payload(type=type, brand=brand, serial=serial, issue=issue)
    eq = facade.book_equipment(customer_id, type=tp, brand=br, serial=sr, issue=is_)
    shot.snapshot_equipment_for_customer(facade, customer_id)
    return eq


# ---------------------------
# Technician controllers
# ---------------------------

def technician_add_task_ctrl(
    facade: SystemFacade,
    *,
    job_id: int,
    description: str,
    hours: str,
    labour_rate: str,
    part_code: Optional[str] = None,
) -> RepairTask:
    """
    A repair task addition shall be performed; job detail snapshot shall be printed.
    """
    desc, hrs, rate, code = validate_task_payload(description=description, hours=hours, labour_rate=labour_rate, part_code=part_code)
    task = facade.add_task(job_id, description=desc, hours=hrs, labour_rate=rate, part_code=code)
    shot.snapshot_job_detail_with_tasks(facade, job_id)
    return task


def technician_mark_assessed_ctrl(facade: SystemFacade, *, job_id: int, technician_id: int) -> Job:
    """
    An assessment shall be marked; ASSESSED jobs shall be printed for technician.
    """
    job = facade.mark_assessed(job_id, technician_id=technician_id)
    shot.snapshot_job_detail_with_tasks(facade, job.id)
    shot.snapshot_jobs_by_status(facade, JobStatus.ASSESSED)
    shot.snapshot_jobs_for_technician(facade, technician_id)
    return job


def technician_book_equipment_for_customer_ctrl(
    facade: SystemFacade,
    *,
    customer_id: int,
    type: str,
    brand: str,
    serial: str,
    issue: str,
) -> Equipment:
    """
    A technician equipment booking (registered customers only) shall be performed; snapshot shall be printed.
    """
    tp, br, sr, is_ = validate_equipment_payload(type=type, brand=brand, serial=serial, issue=issue)
    eq = facade.technician_book_equipment_for_customer(customer_id, type=tp, brand=br, serial=sr, issue=is_)
    shot.snapshot_equipment_for_customer(facade, customer_id)
    return eq


# ---------------------------
# Supplier & Part controllers (shared)
# ---------------------------

def add_supplier_ctrl(facade: SystemFacade, *, name: str, location: str) -> Supplier:
    """
    A supplier creation shall be performed; suppliers snapshot shall be printed.
    """
    sup = facade.add_supplier(name=name, location=location)
    shot.snapshot_suppliers(facade)
    return sup


def remove_supplier_ctrl(facade: SystemFacade, *, supplier_id: int) -> None:
    """
    A supplier removal shall be performed; suppliers snapshot shall be printed.
    """
    facade.remove_supplier(supplier_id)
    shot.snapshot_suppliers(facade)


def add_part_ctrl(facade: SystemFacade, *, supplier_id: int, name: str, unit_cost: float, code: Optional[str] = None):
    """
    A part creation shall be performed; parts snapshot shall be printed for supplier.
    """
    part = facade.add_part(supplier_id, name=name, unit_cost=unit_cost, code=code)
    shot.snapshot_parts(facade, supplier_id=supplier_id)
    return part


def remove_part_ctrl(facade: SystemFacade, *, code: str) -> None:
    """
    A part removal shall be performed; parts snapshot shall be printed (all).
    """
    facade.remove_part(code)
    shot.snapshot_parts(facade, supplier_id=None)
    
def admin_pay_ctrl(facade, job_id: int, mode: str, tendered: float | None):
    """
    A payment shall be applied to the job using the chosen strategy.

    mode: 'full' or 'outstanding'
    tendered: required when mode == 'outstanding'
    """
    m = (mode or "").strip().lower()

    if m.startswith("f"):  # full
        strategy = FullPaymentStrategy()
    elif m.startswith("o"):  # outstanding
        if tendered is None:
            raise ValidationError("Tendered amount shall be provided for outstanding payment.")
        try:
            amt = float(tendered)
        except ValueError as e:
            raise ValidationError("Tendered amount shall be numeric.") from e
        strategy = OutstandingPaymentStrategy(tendered=amt)
    else:
        raise ValidationError("Mode shall be 'full' or 'outstanding'.")

    # Delegate to facade; facade enforces rules (READY required, partial < total, etc.)
    return facade.pay(job_id, strategy)
