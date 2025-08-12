from __future__ import annotations

from typing import Protocol, runtime_checkable, Optional

from eddtech.domain.entities import Job
from eddtech.domain.exceptions import BusinessRuleError


@runtime_checkable
class PaymentStrategy(Protocol):
    """
    A payment strategy shall settle a job's payment state.
    """

    def settle(self, job: Job) -> None:
        """
        The payment state of the given job shall be updated.
        """
        ...


class FullPaymentStrategy:
    """
    Full payment shall mark the job as paid in full.
    """

    def __init__(self, tendered: Optional[float] = None) -> None:
        self.tendered = tendered

    def settle(self, job: Job) -> None:
        if job.total <= 0:
            raise BusinessRuleError("Payment shall require a COSTED job with a positive total.")
        # Tendered amount, when provided, shall be at least the total for full payment.
        if self.tendered is not None and self.tendered < job.total:
            raise BusinessRuleError("Full payment tendered amount shall not be less than the job total.")
        job.set_paid_in_full(True)


class OutstandingPaymentStrategy:
    """
    Partial or outstanding payment shall keep the job unpaid in full.
    Dispatch shall therefore remain blocked by business rule.
    """

    def __init__(self, tendered: float = 0.0) -> None:
        self.tendered = float(tendered)

    def settle(self, job: Job) -> None:
        if job.total <= 0:
            raise BusinessRuleError("Payment shall require a COSTED job with a positive total.")
        if self.tendered >= job.total:
            raise BusinessRuleError("Outstanding payment shall be used when tendered is less than total.")
        job.set_paid_in_full(False)


def strategy_from_mode(mode: str, *, tendered: Optional[float] = None) -> PaymentStrategy:
    """
    A strategy shall be created from a simple mode string: 'full' or 'outstanding'.
    """
    key = (mode or "").strip().lower()
    if key == "full":
        return FullPaymentStrategy(tendered=tendered)
    if key == "outstanding":
        return OutstandingPaymentStrategy(tendered=(tendered or 0.0))
    raise BusinessRuleError(f"Unknown payment mode: {mode!r}")
