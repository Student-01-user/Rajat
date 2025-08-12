from __future__ import annotations

from typing import List

from eddtech.domain.entities import Job, Technician
from eddtech.domain.exceptions import AuthorizationError, NotFoundError
from eddtech.infra.repositories import JobRepo, UserRepo


class TechnicianService:
    """
    Technician-facing queries shall be provided.
    """

    def __init__(self, user_repo: UserRepo, job_repo: JobRepo) -> None:
        self._users = user_repo
        self._jobs = job_repo

    def _require_technician(self, technician_id: int) -> Technician:
        """
        A technician entity shall be required for further operations.
        """
        user = self._users.get(technician_id)
        if not isinstance(user, Technician):
            raise AuthorizationError("Only a technician shall access technician views.")
        return user

    def view_jobs(self, technician_id: int) -> List[Job]:
        """
        All jobs assigned to the technician shall be returned.
        """
        self._require_technician(technician_id)
        return self._jobs.list_by_technician(technician_id)

    def get_job_for_technician(self, job_id: int, technician_id: int) -> Job:
        """
        A job assigned to the given technician shall be returned or an authorization error shall be raised.
        """
        self._require_technician(technician_id)
        job = self._jobs.get(job_id)
        if job.technician_id != technician_id:
            raise AuthorizationError("This job shall be accessed only by its assigned technician.")
        return job
