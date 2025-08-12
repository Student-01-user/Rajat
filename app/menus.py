# eddtech/app/menus.py
from __future__ import annotations
from eddtech.app.controllers import admin_pay_ctrl
from typing import Optional

from eddtech.app.controllers import (
    add_part_ctrl,
    add_supplier_ctrl,
    admin_add_technician_ctrl,
    admin_attach_technician_ctrl,
    admin_book_equipment_for_customer_ctrl,
    admin_broadcast_promo_ctrl,
    admin_cost_ctrl,
    admin_create_job_ctrl,
    admin_dispatch_ctrl,
    admin_flag_customer_ctrl,
    admin_mark_ready_ctrl,
    admin_register_walkin_ctrl,
    admin_upgrade_walkin_ctrl,
    book_equipment_ctrl,
    register_customer_ctrl,
    remove_part_ctrl,
    remove_supplier_ctrl,
    technician_add_task_ctrl,
    technician_book_equipment_for_customer_ctrl,
    technician_mark_assessed_ctrl,
)
from eddtech.app import snapshots as shot
from eddtech.app.validators import (
    ensure_non_empty,
    ensure_positive_float,
    ensure_positive_int,
)
from eddtech.domain.exceptions import DomainError
from eddtech.domain.value_objects import JobStatus
from eddtech.services.auth_service import ADMIN_PASSWORD, ADMIN_USERNAME
from eddtech.app.facade import SystemFacade


# ---------------------------------
# utilities
# ---------------------------------

def _inp(prompt: str) -> str:  # pragma: no cover (I/O)
    return input(prompt).strip()

def _pause() -> None:  # pragma: no cover (I/O)
    input("\nPress Enter to continue...")

def _print(msg: str) -> None:  # pragma: no cover (I/O)
    print(msg, flush=True)

def _error(e: Exception) -> None:  # pragma: no cover (I/O)
    _print(f"\n[ERROR] {e}")


# ---------------------------------
# main menu
# ---------------------------------

def run_main_menu(facade: SystemFacade) -> None:  # pragma: no cover (I/O)
    while True:
        _print("\n=== EDD Technologies — Main Menu ===")
        _print("1) Register (Customer)")
        _print("2) Login")
        _print("0) Exit")
        choice = _inp("Select option: ")

        if choice == "1":
            try:
                name = _inp("Name: ")
                contact = _inp("Contact: ")
                username = _inp("Username: ")
                password = _inp("Password: ")
                register_customer_ctrl(
                    facade,
                    name=name,
                    contact=contact,
                    username=username,
                    password=password,
                )
            except DomainError as e:
                _error(e)
            _pause()

        elif choice == "2":
            try:
                username = _inp("Username: ")
                password = _inp("Password: ")
                user = facade.login(username, password)
                if user.username.lower() == ADMIN_USERNAME.lower():
                    run_admin_menu(facade)
                elif user.is_technician():
                    run_technician_menu(facade, technician_id=user.id)
                else:
                    run_customer_menu(facade, customer_id=user.id)
            except DomainError as e:
                _error(e)
                _pause()

        elif choice == "0":
            _print("Goodbye.")
            break

        else:
            _print("Invalid option.")
            _pause()


# ---------------------------------
# admin menu
# ---------------------------------

def run_admin_menu(facade: SystemFacade) -> None:  # pragma: no cover (I/O)
    while True:
        _print("\n=== Admin Menu ===")
        _print("1) Manage Users → Add Technician")
        _print("2) Create Job")
        _print("3) Attach/Change Technician for Job")
        _print("4) Cost Job")
        _print("5) Mark Ready (notify customer)")
        _print("6) Apply Payment")
        _print("7) Dispatch Job")
        _print("8) Manage Suppliers & Parts")
        _print("9) Flag/Unflag Customer")
        _print("A) Register Walk-in Customer")
        _print("B) Upgrade Walk-in → Registered")
        _print("C) Book Equipment for Customer (on behalf)")
        _print("P) Broadcast Promotion to Registered Customers")
        _print("L) Listings / Snapshots")
        _print("0) Logout")
        choice = _inp("Select option: ")

        try:
            if choice == "1":
                username = _inp("Technician username: ")
                password = _inp("Technician password: ")
                skills = _inp("Skills (comma-separated, optional): ")
                admin_add_technician_ctrl(facade, username=username, password=password, skills_csv=skills)
                _pause()

            elif choice == "2":
                # assist by showing customers and equipment first
                shot.snapshot_customers(facade)
                cid = ensure_positive_int("Customer ID", _inp("Customer ID: "))
                shot.snapshot_equipment_for_customer(facade, cid)
                eid = ensure_positive_int("Equipment ID", _inp("Equipment ID: "))
                # optional technician
                use_tid = _inp("Assign Technician now? (y/n): ").lower().startswith("y")
                tid = None
                if use_tid:
                    shot.snapshot_technicians(facade)
                    tid = ensure_positive_int("Technician ID", _inp("Technician ID: "))
                admin_create_job_ctrl(facade, customer_id=cid, equipment_id=eid, technician_id=tid)
                _pause()

            elif choice == "3":
                shot.snapshot_jobs_all(facade)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                shot.snapshot_technicians(facade)
                tid = ensure_positive_int("Technician ID", _inp("Technician ID: "))
                admin_attach_technician_ctrl(facade, job_id=jid, technician_id=tid)
                _pause()

            elif choice == "4":
                shot.snapshot_jobs_by_status(facade, JobStatus.ASSESSED)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                admin_cost_ctrl(facade, job_id=jid)
                _pause()

            elif choice == "5":
                shot.snapshot_jobs_by_status(facade, JobStatus.COSTED)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                admin_mark_ready_ctrl(facade, job_id=jid)
                _pause()

            elif choice == "6":
                shot.snapshot_jobs_by_status(facade, JobStatus.COSTED)
                shot.snapshot_jobs_by_status(facade, JobStatus.READY)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                mode = ensure_non_empty("Payment mode ('full' or 'outstanding')", _inp("Mode (full/outstanding): "))
                t_raw = _inp("Tendered amount (optional for full; required for outstanding): ").strip()
                tendered = float(t_raw) if t_raw else None
                admin_pay_ctrl(facade, job_id=jid, mode=mode, tendered=tendered)
                _pause()

            elif choice == "7":
                shot.snapshot_jobs_by_status(facade, JobStatus.READY)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                admin_dispatch_ctrl(facade, job_id=jid)
                _pause()

            elif choice == "8":
                run_supplier_menu(facade)

            elif choice == "9":
                shot.snapshot_customers(facade)
                cid = ensure_positive_int("Customer ID", _inp("Customer ID: "))
                flag = _inp("Flag? (y=yes / n=no): ").lower().startswith("y")
                admin_flag_customer_ctrl(facade, customer_id=cid, flagged=flag)
                _pause()

            elif choice.upper() == "A":
                name = _inp("Walk-in Name: ")
                contact = _inp("Contact: ")
                username = _inp("Assign a username: ")
                password = _inp("Set a password: ")
                admin_register_walkin_ctrl(facade, name=name, contact=contact, username=username, password=password)
                _pause()

            elif choice.upper() == "B":
                shot.snapshot_customers(facade)
                cid = ensure_positive_int("Walk-in Customer ID", _inp("Customer ID to upgrade: "))
                admin_upgrade_walkin_ctrl(facade, customer_id=cid)
                _pause()

            elif choice.upper() == "C":
                shot.snapshot_customers(facade)
                cid = ensure_positive_int("Customer ID", _inp("Customer ID (walk-in allowed): "))
                tp = _inp("Equipment Type: ")
                br = _inp("Brand: ")
                sr = _inp("Serial: ")
                is_ = _inp("Issue description: ")
                admin_book_equipment_for_customer_ctrl(facade, customer_id=cid, type=tp, brand=br, serial=sr, issue=is_)
                _pause()

            elif choice.upper() == "P":
                msg = _inp("Promotion message to registered customers: ")
                count = admin_broadcast_promo_ctrl(facade, message=msg)
                _print(f"Broadcast delivered to {count} registered customer(s).")
                _pause()

            elif choice.lower() == "l":
                run_listings_menu(facade)

            elif choice == "0":
                break

            else:
                _print("Invalid option.")
                _pause()

        except DomainError as e:
            _error(e)
            _pause()


# ---------------------------------
# technician menu
# ---------------------------------

def run_technician_menu(facade: SystemFacade, *, technician_id: int) -> None:  # pragma: no cover (I/O)
    while True:
        _print("\n=== Technician Menu ===")
        _print("1) View My Jobs")
        _print("2) Add Task to Job")
        _print("3) Mark Job Assessed")
        _print("4) Book Equipment for Customer (registered only)")
        _print("5) Suppliers & Parts (manage)")
        _print("6) Flag/Unflag Customer")
        _print("0) Logout")
        choice = _inp("Select option: ")

        try:
            if choice == "1":
                shot.snapshot_jobs_for_technician(facade, technician_id)
                _pause()

            elif choice == "2":
                shot.snapshot_jobs_for_technician(facade, technician_id)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                desc = _inp("Task description: ")
                hrs = _inp("Hours: ")
                rate = _inp("Labour rate: ")
                pcode = _inp("Part code (optional): ")
                technician_add_task_ctrl(
                    facade,
                    job_id=jid,
                    description=desc,
                    hours=hrs,
                    labour_rate=rate,
                    part_code=pcode or None,
                )
                _pause()

            elif choice == "3":
                shot.snapshot_jobs_for_technician(facade, technician_id)
                jid = ensure_positive_int("Job ID", _inp("Job ID: "))
                technician_mark_assessed_ctrl(facade, job_id=jid, technician_id=technician_id)
                _pause()

            elif choice == "4":
                shot.snapshot_customers(facade)
                cid = ensure_positive_int("Registered Customer ID", _inp("Customer ID: "))
                tp = _inp("Equipment Type: ")
                br = _inp("Brand: ")
                sr = _inp("Serial: ")
                is_ = _inp("Issue description: ")
                technician_book_equipment_for_customer_ctrl(
                    facade, customer_id=cid, type=tp, brand=br, serial=sr, issue=is_
                )
                _pause()

            elif choice == "5":
                run_supplier_menu(facade)

            elif choice == "6":
                shot.snapshot_customers(facade)
                cid = ensure_positive_int("Customer ID", _inp("Customer ID: "))
                flag = _inp("Flag? (y=yes / n=no): ").lower().startswith("y")
                # same controller as admin (permission is allowed per brief)
                admin_flag_customer_ctrl(facade, customer_id=cid, flagged=flag)
                _pause()

            elif choice == "0":
                break

            else:
                _print("Invalid option.")
                _pause()

        except DomainError as e:
            _error(e)
            _pause()


# ---------------------------------
# customer menu
# ---------------------------------

def run_customer_menu(facade: SystemFacade, *, customer_id: int) -> None:  # pragma: no cover (I/O)
    while True:
        _print("\n=== Customer Menu ===")
        _print("1) Book Equipment for Repair")
        _print("2) View My Equipment")
        _print("3) View My Jobs")
        _print("4) View My Notifications")
        _print("0) Logout")
        choice = _inp("Select option: ")

        try:
            if choice == "1":
                tp = _inp("Equipment Type: ")
                br = _inp("Brand: ")
                sr = _inp("Serial: ")
                is_ = _inp("Issue description: ")
                book_equipment_ctrl(
                    facade,
                    customer_id=customer_id,
                    type=tp,
                    brand=br,
                    serial=sr,
                    issue=is_,
                )
                _pause()

            elif choice == "2":
                shot.snapshot_equipment_for_customer(facade, customer_id)
                _pause()

            elif choice == "3":
                shot.snapshot_jobs_for_customer(facade, customer_id)
                _pause()

            elif choice == "4":
                shot.snapshot_notifications_for_customer(facade, customer_id)
                _pause()

            elif choice == "0":
                break

            else:
                _print("Invalid option.")
                _pause()

        except DomainError as e:
            _error(e)
            _pause()


# ---------------------------------
# supplier & listings submenus
# ---------------------------------

def run_supplier_menu(facade: SystemFacade) -> None:  # pragma: no cover (I/O)
    while True:
        _print("\n--- Suppliers & Parts ---")
        _print("1) Add Supplier")
        _print("2) Remove Supplier")
        _print("3) List Suppliers")
        _print("4) Add Part")
        _print("5) Remove Part")
        _print("6) List Parts (All)")
        _print("7) List Parts (By Supplier)")
        _print("0) Back")
        choice = _inp("Select option: ")

        try:
            if choice == "1":
                name = _inp("Supplier name: ")
                loc = _inp("Location: ")
                add_supplier_ctrl(facade, name=name, location=loc)
                _pause()

            elif choice == "2":
                shot.snapshot_suppliers(facade)
                sid = ensure_positive_int("Supplier ID", _inp("Supplier ID: "))
                remove_supplier_ctrl(facade, supplier_id=sid)
                _pause()

            elif choice == "3":
                shot.snapshot_suppliers(facade)
                _pause()

            elif choice == "4":
                shot.snapshot_suppliers(facade)
                sid = ensure_positive_int("Supplier ID", _inp("Supplier ID: "))
                name = _inp("Part name: ")
                unit = ensure_positive_float("Unit cost", _inp("Unit cost: "))
                code = _inp("Part code (optional): ")
                add_part_ctrl(facade, supplier_id=sid, name=name, unit_cost=unit, code=(code or None))
                _pause()

            elif choice == "5":
                shot.snapshot_parts(facade)
                code = _inp("Part code: ")
                remove_part_ctrl(facade, code=code)
                _pause()

            elif choice == "6":
                shot.snapshot_parts(facade)
                _pause()

            elif choice == "7":
                shot.snapshot_suppliers(facade)
                sid = ensure_positive_int("Supplier ID", _inp("Supplier ID: "))
                shot.snapshot_parts(facade, supplier_id=sid)
                _pause()

            elif choice == "0":
                break

            else:
                _print("Invalid option.")
                _pause()

        except DomainError as e:
            _error(e)
            _pause()


def run_listings_menu(facade: SystemFacade) -> None:  # pragma: no cover (I/O)
    while True:
        _print("\n--- Listings / Snapshots ---")
        _print("1) Users (All)")
        _print("2) Customers")
        _print("3) Technicians")
        _print("4) Jobs (All)")
        _print("5) Jobs by Status")
        _print("6) Suppliers")
        _print("7) Parts (All)")
        _print("0) Back")
        choice = _inp("Select option: ")

        if choice == "1":
            shot.snapshot_users(facade)
            _pause()
        elif choice == "2":
            shot.snapshot_customers(facade)
            _pause()
        elif choice == "3":
            shot.snapshot_technicians(facade)
            _pause()
        elif choice == "4":
            shot.snapshot_jobs_all(facade)
            _pause()
        elif choice == "5":
            _print("Statuses: CREATED, ASSESSED, COSTED, READY, DISPATCHED")
            key = _inp("Enter status: ").upper()
            try:
                status = JobStatus[key]
            except KeyError:
                _print("Invalid status.")
                _pause()
                continue
            shot.snapshot_jobs_by_status(facade, status)
            _pause()
        elif choice == "6":
            shot.snapshot_suppliers(facade)
            _pause()
        elif choice == "7":
            shot.snapshot_parts(facade)
            _pause()
        elif choice == "0":
            break
        else:
            _print("Invalid option.")
            _pause()
