def test_ready_triggers_notification(facade):
    c = facade.register_customer(name="Note C", contact="n@x", username="notec", password="pw")
    e = facade.book_equipment(c.id, type="PC", brand="Dell", serial="D-1", issue="Fan")
    t = facade.admin_add_technician(username="tekN", password="pw")
    j = facade.create_job(customer_id=c.id, equipment_id=e.id, technician_id=t.id)
    facade.add_task(j.id, description="Clean", hours=0.3, labour_rate=200.0)
    facade.mark_assessed(j.id, technician_id=t.id)
    facade.cost_and_mark_costed(j.id)
    facade.mark_ready(j.id)
    # verify at least one notification for the customer
    notes = facade._notifications.list_notifications(c.id)
    assert any(n.event_type == "READY" for n in notes)

def test_broadcast_promotion_to_registered_customers(facade):
    c1 = facade.register_customer(name="R1", contact="r1@x", username="r1", password="pw")
    c2 = facade.register_customer(name="R2", contact="r2@x", username="r2", password="pw")
    sent = facade.broadcast_promotion("10% OFF")
    assert sent >= 2
    # verify both received a PROMO note
    for c in (c1, c2):
        notes = facade._notifications.list_notifications(c.id)
        assert any(n.event_type == "PROMO" and "10% OFF" in n.message for n in notes)
