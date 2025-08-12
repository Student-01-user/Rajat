from __future__ import annotations

from eddtech.domain.factories import EntityFactory
from eddtech.infra.repositories import (
    EquipmentRepo,
    JobRepo,
    PartRepo,
    SupplierRepo,
    UserRepo,
)
from eddtech.services.auth_service import ADMIN_PASSWORD, ADMIN_USERNAME
from eddtech.services.notification_service import NotificationService
from eddtech.app.facade import SystemFacade


def build_facade_with_seed() -> SystemFacade:
    """
    A fully wired facade with minimal seed data shall be returned.
    Policy notes:
      - Admin account shall be pre-created with static credentials (Admin/Admin01).
      - No technicians or customers shall be pre-created (must register/create via menus).
      - One supplier and two parts shall be seeded for costing demos.
    """
    # repositories and services shall be initialised
    users = UserRepo()
    equipment = EquipmentRepo()
    jobs = JobRepo()
    suppliers = SupplierRepo()
    parts = PartRepo()
    notifications = NotificationService()

    facade = SystemFacade(
        users=users,
        equipment=equipment,
        jobs=jobs,
        suppliers=suppliers,
        parts=parts,
        notifications=notifications,
    )

    # seed: static Admin (required for login)
    admin = EntityFactory.create_admin(ADMIN_USERNAME, ADMIN_PASSWORD)
    users.add(admin)

    # seed: a supplier + a couple of parts (helps demonstrate parts on tasks/costing)
    sup = facade.add_supplier(name="Alpha Spares", location="Warehouse A")
    facade.add_part(sup.id, name="Generic Screen", unit_cost=120.00)
    facade.add_part(sup.id, name="Battery Pack", unit_cost=60.00)

    return facade
