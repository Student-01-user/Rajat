from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Set, Tuple

from eddtech.domain.exceptions import ValidationError


def _strip(s: Optional[str]) -> str:
    """
    A safe strip shall be applied to optional strings.
    """
    return (s or "").strip()


# ---------------------------
# Basic field validators
# ---------------------------

def ensure_non_empty(label: str, value: Optional[str]) -> str:
    """
    A non-empty, trimmed string shall be required.
    """
    v = _strip(value)
    if not v:
        raise ValidationError(f"{label} shall not be empty.")
    return v


def ensure_positive_int(label: str, value: Optional[str]) -> int:
    """
    A positive integer shall be required.
    """
    s = ensure_non_empty(label, value)
    try:
        n = int(s)
    except ValueError as e:
        raise ValidationError(f"{label} shall be an integer.") from e
    if n <= 0:
        raise ValidationError(f"{label} shall be a positive integer.")
    return n


def ensure_non_negative_int(label: str, value: Optional[str]) -> int:
    """
    A non-negative integer shall be required.
    """
    s = ensure_non_empty(label, value)
    try:
        n = int(s)
    except ValueError as e:
        raise ValidationError(f"{label} shall be an integer.") from e
    if n < 0:
        raise ValidationError(f"{label} shall be a non-negative integer.")
    return n


def ensure_positive_float(label: str, value: Optional[str]) -> float:
    """
    A positive float shall be required.
    """
    s = ensure_non_empty(label, value)
    try:
        x = float(s)
    except ValueError as e:
        raise ValidationError(f"{label} shall be a number.") from e
    if x <= 0:
        raise ValidationError(f"{label} shall be positive.")
    return x


def ensure_non_negative_float(label: str, value: Optional[str]) -> float:
    """
    A non-negative float shall be required.
    """
    s = ensure_non_empty(label, value)
    try:
        x = float(s)
    except ValueError as e:
        raise ValidationError(f"{label} shall be a number.") from e
    if x < 0:
        raise ValidationError(f"{label} shall be non-negative.")
    return x


# ---------------------------
# Domain-specific helpers
# ---------------------------

def normalize_username(username: Optional[str]) -> str:
    """
    A username shall be normalised for lookups and stored as given by the user interface.
    """
    u = ensure_non_empty("Username", username)
    return u


def parse_csv_set(value: Optional[str]) -> Set[str]:
    """
    A comma-separated list shall be parsed into a set of non-empty, trimmed tokens.
    """
    s = _strip(value)
    if not s:
        return set()
    return {t.strip() for t in s.split(",") if t.strip()}


def validate_equipment_payload(
    *,
    type: Optional[str],
    brand: Optional[str],
    serial: Optional[str],
    issue: Optional[str],
) -> Tuple[str, str, str, str]:
    """
    An equipment payload shall be validated and normalised.
    """
    return (
        ensure_non_empty("Type", type),
        ensure_non_empty("Brand", brand),
        ensure_non_empty("Serial", serial),
        ensure_non_empty("Issue", issue),
    )


def validate_task_payload(
    *,
    description: Optional[str],
    hours: Optional[str],
    labour_rate: Optional[str],
    part_code: Optional[str] = None,
) -> Tuple[str, float, float, Optional[str]]:
    """
    A repair task payload shall be validated and normalised.
    """
    desc = ensure_non_empty("Description", description)
    hrs = ensure_positive_float("Hours", hours)
    rate = ensure_positive_float("Labour rate", labour_rate)
    code = _strip(part_code) or None
    return desc, hrs, rate, code
