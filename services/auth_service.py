# eddtech/services/auth_service.py
from __future__ import annotations

from typing import Optional

from eddtech.domain.entities import User, Customer
from eddtech.domain.exceptions import AuthorizationError, NotFoundError, ValidationError
from eddtech.infra.repositories import UserRepo


ADMIN_USERNAME = "Admin"
ADMIN_PASSWORD = "Admin01"


def _norm(value: Optional[str]) -> str:
    return (value or "").strip()


class AuthService:
    """
    An authentication service shall validate credentials against in-memory users.
    Admin credentials shall be static, while all other users shall require prior registration.
    """

    def __init__(self, user_repo: UserRepo) -> None:
        self._users = user_repo

    def login(self, username: str, password: str) -> User:
        """
        A user shall be returned when credentials are valid.

        Rules enforced:
          - Admin must use static credentials (Admin / Admin01) and must exist in the repo (seeded).
          - Non-admin users must have been registered already; no implicit creation is performed.
          - Walk-in customers shall not log in (upgrade required).
          - Password mismatches shall raise AuthorizationError.
        """
        uname = _norm(username)
        pwd = password or ""

        if not uname:
            raise ValidationError("Username shall not be empty.")
        if not pwd:
            raise ValidationError("Password shall not be empty.")

        # Admin static credentials
        if uname.lower() == ADMIN_USERNAME.lower():
            if pwd != ADMIN_PASSWORD:
                raise AuthorizationError("Invalid admin credentials.")
            try:
                return self._users.get_by_username(ADMIN_USERNAME)
            except NotFoundError as e:
                raise NotFoundError("Admin account not found; seeding shall be performed first.") from e

        # Non-admin path
        try:
            user = self._users.get_by_username(uname)
        except NotFoundError as e:
            raise NotFoundError("User not found. Registration shall be completed before login.") from e

        if user.is_admin():
            raise AuthorizationError("Admin login shall use static credentials only.")

        if user.password != pwd:
            raise AuthorizationError("Invalid credentials.")

        # Optional strictness: block Walk-In customer login
        if isinstance(user, Customer) and not user.profile.is_registered:
            raise AuthorizationError("Walk-in customers shall not log in. Ask the Centre Administrator to upgrade or book on your behalf.")

        return user
