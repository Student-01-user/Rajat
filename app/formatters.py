from __future__ import annotations

from typing import Iterable, List, Mapping, Sequence, Tuple, Any, Optional

from eddtech.domain.entities import (
    Customer,
    Equipment,
    Job,
    Part,
    RepairTask,
    Supplier,
    Technician,
    User,
)
from eddtech.domain.value_objects import JobStatus


def _stringify(value: Any) -> str:
    """
    A safe string conversion shall be provided for table cells.
    """
    if value is None:
        return "-"
    if isinstance(value, float):
        # Monetary and hour values shall be rendered with two decimals.
        return f"{value:.2f}"
    return str(value)


def _compute_widths(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> List[int]:
    """
    Column widths shall be computed from headers and row contents.
    """
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(widths):
                widths[i] = max(widths[i], len(cell))
            else:
                widths.append(len(cell))
    return widths


def _hline(widths: Sequence[int]) -> str:
    """
    A horizontal border shall be produced for the table.
    """
    parts = ["+" + "+".join("-" * (w + 2) for w in widths) + "+"]
    return parts[0]


def _render_row(values: Sequence[str], widths: Sequence[int]) -> str:
    """
    A single row shall be rendered with padding.
    """
    cells = []
    for i, w in enumerate(widths):
        text = values[i] if i < len(values) else ""
        cells.append(" " + text.ljust(w) + " ")
    return "|" + "|".join(cells) + "|"


def _tabulate(headers: Sequence[str], rows: Sequence[Sequence[str]], title: Optional[str] = None) -> str:
    """
    A simple ASCII table with a boxed border shall be produced.
    """
    str_rows = [[_stringify(c) for c in r] for r in rows]
    widths = _compute_widths(list(headers), str_rows)
    line = _hline(widths)
    out: List[str] = []

    # Optional title with border
    if title:
        out.append(line)
        title_cell = " " + title + " "
        total_width = sum(widths) + 3 * len(widths) + 1  # borders and spaces
        # Cap title to available width if necessary
        if len(title_cell) > total_width - 2:
            title_cell = title_cell[: total_width - 5] + "... "
        out.append("|" + title_cell.ljust(total_width - 2) + "|")

    out.append(line)
    out.append(_render_row(list(headers), widths))
    out.append(line)
    for r in str_rows:
        out.append(_render_row(r, widths))
    out.append(line)
    return "\n".join(out)


# ---------------------------
# Users / Customers / Technicians
# ---------------------------

def users_table(users: Iterable[User], *, title: str = "Users") -> str:
    """
    A table of all users shall be returned.
    """
    rows = []
    for u in users:
        rows.append([u.id, u.username, u.role])
    return _tabulate(["ID", "Username", "Role"], rows, title)


def customers_table(customers: Iterable[Customer], *, title: str = "Customers") -> str:
    """
    A table of customers with registration and flagged status shall be returned.
    """
    rows = []
    for c in customers:
        rows.append([
            c.id,
            c.username,
            c.profile.name,
            c.profile.contact,
            c.profile.status.value,
            "Yes" if c.flagged else "No",
        ])
    return _tabulate(["ID", "Username", "Name", "Contact", "Status", "Flagged"], rows, title)


def technicians_table(technicians: Iterable[Technician], *, title: str = "Technicians") -> str:
    """
    A table of technicians with skills shall be returned.
    """
    rows = []
    for t in technicians:
        skills = ", ".join(sorted(s for s in t.skills)) if t.skills else "-"
        rows.append([t.id, t.username, skills])
    return _tabulate(["ID", "Username", "Skills"], rows, title)


# ---------------------------
# Equipment
# ---------------------------

def equipment_table(items: Iterable[Equipment], *, title: str = "Equipment") -> str:
    """
    A table of equipment items shall be returned.
    """
    rows = []
    for e in items:
        rows.append([e.id, e.owner_id, e.type, e.brand, e.serial, e.issue])
    return _tabulate(["ID", "OwnerID", "Type", "Brand", "Serial", "Issue"], rows, title)


# ---------------------------
# Jobs & Tasks
# ---------------------------

def jobs_table(jobs: Iterable[Job], *, title: str = "Jobs") -> str:
    """
    A table of summarized jobs shall be returned.
    """
    rows = []
    for j in jobs:
        status = j.status.value if isinstance(j.status, JobStatus) else str(j.status)
        rows.append([j.id, j.customer_id, j.equipment_id, j.technician_id or "-", status, j.total, "Yes" if j.paid_in_full else "No"])
    return _tabulate(["JobID", "CustomerID", "EquipmentID", "TechnicianID", "Status", "Total", "PaidInFull"], rows, title)


def job_header(job: Job, *, title: str = "Job Detail") -> str:
    """
    A one-row header for a specific job shall be returned.
    """
    status = job.status.value if isinstance(job.status, JobStatus) else str(job.status)
    row = [[job.id, job.customer_id, job.equipment_id, job.technician_id or "-", status, job.total, "Yes" if job.paid_in_full else "No"]]
    return _tabulate(["JobID", "CustomerID", "EquipmentID", "TechnicianID", "Status", "Total", "PaidInFull"], row, title)


def tasks_table(tasks: Iterable[RepairTask], *, title: str = "Repair Tasks") -> str:
    """
    A table of tasks with labour and part references shall be returned.
    """
    rows = []
    for t in tasks:
        rows.append([t.id, t.description, t.hours, t.labour_rate, t.labour_cost, t.part_code or "-"])
    return _tabulate(["TaskID", "Description", "Hours", "Rate", "LabourSubtotal", "PartCode"], rows, title)


# ---------------------------
# Suppliers & Parts
# ---------------------------

def suppliers_table(items: Iterable[Supplier], *, title: str = "Suppliers") -> str:
    """
    A table of suppliers shall be returned.
    """
    rows = []
    for s in items:
        rows.append([s.id, s.name, s.location, len(s.parts)])
    return _tabulate(["SupplierID", "Name", "Location", "#Parts"], rows, title)


def parts_table(items: Iterable[Part], *, title: str = "Parts") -> str:
    """
    A table of parts shall be returned.
    """
    rows = []
    for p in items:
        rows.append([p.code, p.name, p.supplier_id, p.unit_cost])
    return _tabulate(["Code", "Name", "SupplierID", "UnitCost"], rows, title)


# ---------------------------
# Notifications
# ---------------------------

def notifications_table(records: Iterable[Mapping[str, Any] | Any], *, title: str = "Notifications") -> str:
    """
    A generic notifications table shall be returned.
    Accepts dict-like objects or dataclass-like objects with attributes.
    """
    rows: List[List[str]] = []

    for r in records:
        # Extract attributes safely
        if isinstance(r, dict):
            rid = r.get("id")
            cid = r.get("customer_id")
            et = r.get("event_type")
            msg = r.get("message")
            ts = r.get("timestamp")
        else:
            # Fallback to attribute access
            rid = getattr(r, "id", None)
            cid = getattr(r, "customer_id", None)
            et = getattr(r, "event_type", None)
            msg = getattr(r, "message", None)
            ts = getattr(r, "timestamp", None)
        rows.append([rid, cid, et, msg, ts])

    return _tabulate(["ID", "CustomerID", "Event", "Message", "Timestamp"], rows, title)
