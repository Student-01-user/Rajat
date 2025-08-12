# eddtech/services/supplier_service.py
from __future__ import annotations

from typing import List, Optional

from eddtech.domain.entities import Part, Supplier
from eddtech.domain.factories import EntityFactory
from eddtech.infra.repositories import PartRepo, SupplierRepo


class SupplierService:
    """
    Supplier and part operations shall be provided.
    """

    def __init__(self, supplier_repo: SupplierRepo, part_repo: PartRepo) -> None:
        self._suppliers = supplier_repo
        self._parts = part_repo

    # ------------- suppliers -------------

    def add_supplier(self, *, name: str, location: str) -> Supplier:
        """
        A supplier shall be created and stored.
        """
        supplier = EntityFactory.create_supplier(name=name, location=location)
        self._suppliers.add(supplier)
        return supplier

    def remove_supplier(self, supplier_id: int) -> None:
        """
        A supplier shall be removed. All parts belonging to the supplier shall be removed as well.
        """
        # ensure supplier exists
        self._suppliers.get(supplier_id)

        # cascade delete parts for this supplier
        for p in list(self._parts.list_by_supplier(supplier_id)):
            self._parts.remove_by_code(p.code)

        self._suppliers.remove(supplier_id)

    def list_suppliers(self) -> List[Supplier]:
        """
        All suppliers shall be returned.
        """
        return self._suppliers.list_all()

    # ------------- parts -------------

    def add_part(self, supplier_id: int, *, name: str, unit_cost: float, code: Optional[str] = None) -> Part:
        """
        A part shall be created for the given supplier and stored.
        """
        # ensure supplier exists
        self._suppliers.get(supplier_id)

        part = EntityFactory.create_part(supplier_id=supplier_id, name=name, unit_cost=unit_cost, code=code)
        self._parts.add(part)
        return part

    def remove_part(self, code: str) -> None:
        """
        A part shall be removed by its code.
        """
        self._parts.remove_by_code(code)

    def list_parts(self) -> List[Part]:
        """
        All parts shall be returned.
        """
        return self._parts.list_all()

    def list_parts_by_supplier(self, supplier_id: int) -> List[Part]:
        """
        All parts for a supplier shall be returned.
        When the supplier has been removed, an empty list shall be returned.
        """
        # No supplier existence check here by design: after deletion, this shall return [].
        return self._parts.list_by_supplier(supplier_id)
