def test_supplier_crud_and_cascade(facade):
    s = facade.add_supplier(name="Beta Spares", location="Warehouse B")
    p = facade.add_part(s.id, name="Thermal Paste", unit_cost=50.0, code="TP-001")
    assert any(x.code == "TP-001" for x in facade.list_parts_by_supplier(s.id))
    # remove supplier shall cascade remove its parts
    facade.remove_supplier(s.id)
    assert len(facade.list_parts_by_supplier(s.id)) == 0
