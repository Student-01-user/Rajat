from eddtech.domain.value_objects import CustomerStatus

def test_register_and_book_equipment_by_customer(facade):
    c = facade.register_customer(name="Alice", contact="a@x", username="alice", password="pw")
    # login not strictly needed for tests; facade can be used directly
    e = facade.book_equipment(c.id, type="Laptop", brand="Lenovo", serial="SN-1", issue="No boot")
    items = facade.equipment_for_customer(c.id)
    assert any(x.id == e.id for x in items)

def test_walkin_registration_and_admin_booking(facade):
    w = facade.admin_register_walkin(name="Bob W", contact="b@x", username="bobw", password="pw")
    assert w.profile.status == CustomerStatus.WALKIN
    # Admin booking allowed for walk-in
    e = facade.admin_book_equipment_for_customer(w.id, type="Phone", brand="Nokia", serial="P-1", issue="Cracked")
    items = facade.equipment_for_customer(w.id)
    assert any(x.id == e.id for x in items)

def test_upgrade_walkin_to_registered(facade):
    w = facade.admin_register_walkin(name="Cara W", contact="c@x", username="caraw", password="pw")
    u2 = facade.upgrade_walkin(w.id)
    assert u2.profile.is_registered
