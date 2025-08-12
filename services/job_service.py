from __future__ import annotations

from typing import Optional

from eddtech.domain.entities import Customer, Job, RepairTask, Technician
from eddtech.domain.exceptions import AuthorizationError, BusinessRuleError, NotFoundError, ValidationError
from eddtech.domain.factories import EntityFactory
from eddtech.domain.value_objects import JobStatus
from eddtech.infra.repositories import EquipmentRepo, JobRepo, UserRepo
from eddtech.services.notification_service import NotificationService


class JobService:
    """
    Job lifecycle operations shall be provided:
      - create job (optionally assign technician)
      - attach/replace technician
      - add repair tasks
      - mark assessed (by assigned technician)
      - mark ready (publishes notification)
      - dispatch (requires full payment)
    """

    def __init__(
        self,
        user_repo: UserRepo,
        equipment_repo: EquipmentRepo,
        job_repo: JobRepo,
        notifications: NotificationService,
    ) -> None:
        self._users = user_repo
        self._equipment = equipment_repo
        self._jobs = job_repo
        self._notifications = notifications

    # ------------- helpers -------------

    def _require_customer(self, customer_id: int) -> Customer:
        user = self._users.get(customer_id)
        if not isinstance(user, Customer):
            raise NotFoundError(f"Customer not found: id={customer_id}")
        return user

    def _require_technician(self, technician_id: int) -> Technician:
        user = self._users.get(technician_id)
        if not isinstance(user, Technician):
            raise NotFoundError(f"Technician not found: id={technician_id}")
        return user

    def _require_job(self, job_id: int) -> Job:
        return self._jobs.get(job_id)

    # ------------- creation & assignment -------------

    def create_job(self, customer_id: int, equipment_id: int, technician_id: Optional[int] = None) -> Job:
        """
        A job shall be created for the given customer/equipment.
        When technician_id is supplied, assignment shall be validated.
        The equipment owner shall match the customer id.
        """
        customer = self._require_customer(customer_id)
        equipment = self._equipment.get(equipment_id)
        if equipment.owner_id != customer.id:
            raise AuthorizationError("The equipment owner shall match the customer creating the job.")

        if technician_id is not None:
            self._require_technician(technician_id)

        job = EntityFactory.create_job(customer_id=customer.id, equipment_id=equipment.id, technician_id=technician_id)
        self._jobs.add(job)
        return job

    def attach_technician(self, job_id: int, technician_id: int) -> Job:
        """
        A technician shall be attached or replaced for an existing job.
        """
        job = self._require_job(job_id)
        self._require_technician(technician_id)
        job.attach_technician(technician_id)
        self._jobs.update(job)
        return job

    # ------------- tasks -------------

    def add_task(
        self,
        job_id: int,
        *,
        description: str,
        hours: float,
        labour_rate: float,
        part_code: Optional[str] = None,
    ) -> RepairTask:
        """
        A repair task shall be appended to the job while it is not dispatched.
        """
        job = self._require_job(job_id)
        if job.status == JobStatus.DISPATCHED:
            raise BusinessRuleError("Task addition shall be blocked after dispatch.")

        task = EntityFactory.create_repair_task(
            description=description,
            hours=hours,
            labour_rate=labour_rate,
            part_code=part_code,
        )
        job.add_task(task)
        self._jobs.update(job)
        return task

    # ------------- lifecycle -------------

    def mark_assessed(self, job_id: int, *, technician_id: int) -> Job:
        """
        The job shall be marked ASSESSED by its assigned technician with at least one task present.
        """
        job = self._require_job(job_id)
        self._require_technician(technician_id)  # existence check
        job.mark_assessed(technician_id)
        self._jobs.update(job)
        return job

    def mark_costed(self, job_id: int, *, total: float) -> Job:
        """
        The job shall be marked COSTED after assessment with a non-negative total.
        """
        job = self._require_job(job_id)
        job.mark_costed(total)
        self._jobs.update(job)
        return job

    def mark_ready(self, job_id: int) -> Job:
        """
        The job shall move to READY and a notification shall be published to the customer.
        """
        job = self._require_job(job_id)
        job.mark_ready()
        self._jobs.update(job)

        # Notify the customer that the equipment is ready for collection.
        self._notifications.publish(
            customer_id=job.customer_id,
            event_type="READY",
            message=f"Your equipment for Job #{job.id} is ready for collection.",
        )
        return job

    def dispatch(self, job_id: int) -> Job:
        """
        The job shall be dispatched only when READY and paid in full.
        """
        job = self._require_job(job_id)
        job.mark_dispatched()
        self._jobs.update(job)
        return job

    # ------------- queries -------------

    def list_jobs_by_status(self, status: JobStatus):
        """
        A list of jobs by status shall be returned.
        """
        return self._jobs.list_by_status(status)

    def list_jobs_by_customer(self, customer_id: int):
        """
        A list of jobs for a customer shall be returned.
        """
        self._require_customer(customer_id)
        return self._jobs.list_by_customer(customer_id)

    def list_jobs_by_technician(self, technician_id: int):
        """
        A list of jobs for a technician shall be returned.
        """
        self._require_technician(technician_id)
        return self._jobs.list_by_technician(technician_id)
