from __future__ import annotations

from typing import Optional

from eddtech.domain.entities import Job, RepairTask
from eddtech.domain.exceptions import BusinessRuleError, NotFoundError, ValidationError
from eddtech.domain.value_objects import JobStatus
from eddtech.infra.repositories import JobRepo, PartRepo
from eddtech.services.payment import PaymentStrategy


class BillingService:
    """
    Costing and payment operations shall be provided.
    """

    def __init__(self, job_repo: JobRepo, part_repo: PartRepo) -> None:
        self._jobs = job_repo
        self._parts = part_repo

    # ------------- costing -------------

    def _task_total(self, task: RepairTask) -> float:
        """
        A single task total (labour + optional part) shall be computed.
        """
        total = task.labour_cost
        if task.part_code:
            # A referenced part shall exist; otherwise a NotFoundError shall be raised.
            part = self._parts.get_by_code(task.part_code)
            total += part.unit_cost
        return total

    def compute_total(self, job_id: int) -> float:
        """
        The total for a job shall be computed from its tasks.

        Rules:
          - Job must be in ASSESSED state (i.e., technician has completed assessment).
          - At least one task must be present.
        """
        job = self._jobs.get(job_id)

        if job.status != JobStatus.ASSESSED:
            raise BusinessRuleError("Costing shall be performed only after assessment (status=ASSESSED).")
        if not job.tasks:
            raise BusinessRuleError("Costing shall require at least one task.")

        running = 0.0
        for t in job.tasks:
            running += self._task_total(t)
        return round(running, 2)

    # ------------- payment -------------

    def pay(self, job_id: int, strategy: PaymentStrategy) -> Job:
        """
        A payment strategy shall be applied to a job.

        Rules:
          - Job must be COSTED or READY.
          - Strategy shall set the job's paid_in_full flag.
        """
        job = self._jobs.get(job_id)

        if job.status not in (JobStatus.COSTED, JobStatus.READY):
            raise BusinessRuleError("Payment shall require job to be COSTED or READY.")

        strategy.settle(job)
        self._jobs.update(job)
        return job
