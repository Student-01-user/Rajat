# eddtech/services/customer_service.py
from __future__ import annotations

from typing import Optional

from eddtech.domain.entities import Customer, Equipment
from eddtech.domain.exceptions import AuthorizationError, NotFoundError, ValidationError
from eddtech.domain.factories import EntityFactory
from eddtech.domain.value_objects import CustomerProfile
from eddtech.infra.repositories import EquipmentRepo, UserRepo
from eddtech.services.notification_service import CustomerSubscriber, NotificationService


class CustomerService:
    """
    Customer-focused operations shall be provided:
      - registration (self-service, registered customers)
      - admin-created walk-in registration (status WalkIn)
      - upgrade of walk-in to registered
      - equipment booking (registered customers only)
      - admin/on-behalf booking (walk-in allowed)
      - flag/unflag customer state
    """

    def __init__(self, user_repo: UserRepo, equipment_repo: EquipmentRepo, notifications: NotificationService) -> None:
        self._users = user_repo
        self._equipment = equipment_repo
        self._notifications = notifications

    # ------------- registration -------------

    def register(
        self,
        *,
        name: str,
        contact: str,
        username: str,
        password: str,
        as_registered: bool = True,
    ) -> Customer:
        """
        A customer shall self-register. For this prototype, registration defaults to Registered.
        A notification subscriber shall be attached immediately.
        """
        username_key = (username or "").strip().lower()
        if not username_key:
            raise ValidationError("Username shall not be empty.")
        if self._users.exists_username(username_key):
            raise ValidationError(f"Username already exists: {username}")

        profile: CustomerProfile = EntityFactory.create_customer_profile(
            name=name,
            contact=contact,
            registered=as_registered,
        )
        customer: Customer = EntityFactory.create_customer(username=username, password=password, profile=profile)
        self._users.add(customer)

        # auto-subscribe the new customer for notifications
        self._notifications.subscribe(customer.id, CustomerSubscriber(customer.id))
        return customer

    def register_walkin(
        self,
        *,
        name: str,
        contact: str,
        username: str,
        password: str,
    ) -> Customer:
        """
        A walk-in customer shall be created by Admin with status WalkIn.
        """
        return self.register(name=name, contact=contact, username=username, password=password, as_registered=False)

    def upgrade(self, customer_id: int) -> Customer:
        """
        A walk-in customer shall be upgraded to registered.
        """
        user = self._users.get(customer_id)
        if not isinstance(user, Customer):
            raise NotFoundError(f"Customer not found: id={customer_id}")
        if user.profile.is_registered:
            return user  # already registered, idempotent

        user.profile = user.profile.as_registered()  # dataclass field reassignment is allowed
        self._users.update(user)
        return user

    # ------------- booking -------------

    def book_equipment(
        self,
        customer_id: int,
        *,
        type: str,
        brand: str,
        serial: str,
        issue: str,
    ) -> Equipment:
        """
        Only a registered customer shall be allowed to book equipment for repair.
        """
        user = self._users.get(customer_id)
        if not isinstance(user, Customer):
            raise NotFoundError(f"Customer not found: id={customer_id}")
        if not user.profile.is_registered:
            raise AuthorizationError("Only registered customers shall book equipment. Please upgrade first.")

        equipment = EntityFactory.create_equipment(
            owner_id=user.id,
            type=type,
            brand=brand,
            serial=serial,
            issue=issue,
        )
        self._equipment.add(equipment)
        return equipment

    def book_equipment_admin(
        self,
        customer_id: int,
        *,
        type: str,
        brand: str,
        serial: str,
        issue: str,
    ) -> Equipment:
        """
        An admin/on-behalf booking shall be allowed for any customer, including walk-ins.
        """
        user = self._users.get(customer_id)
        if not isinstance(user, Customer):
            raise NotFoundError(f"Customer not found: id={customer_id}")

        equipment = EntityFactory.create_equipment(
            owner_id=user.id,
            type=type,
            brand=brand,
            serial=serial,
            issue=issue,
        )
        self._equipment.add(equipment)
        return equipment

    # ------------- flags -------------

    def set_flagged(self, customer_id: int, flagged: bool = True) -> Customer:
        """
        A customer's flagged state shall be toggled.
        """
        user = self._users.get(customer_id)
        if not isinstance(user, Customer):
            raise NotFoundError(f"Customer not found: id={customer_id}")
        user.flagged = bool(flagged)
        self._users.update(user)
        return user
