import pytest
from eddtech.domain.exceptions import BusinessRuleError, NotFoundError
from eddtech.services.payment import OutstandingPaymentStrategy

def _mk_ready_costed_job(facade):
    c = facade.register_customer(name="Bill C", contact="b@x", username="billc", password="pw")
    e = facade.book_equipment(c.id, type="Tablet", brand="Apple", serial="AP-1", issue="Black screen")
    t = facade.admin_add_technician(username="tekB", password="pw")
    j = facade.create_job(customer_id=c.id, equipment_id=e.id, technician_id=t.id)
    # use a valid part code to make costing succeed
    code = facade.list_parts()[0].code
    facade.add_task(j.id, description="Replace part", hours=1.0, labour_rate=400.0, part_code=code)
    facade.mark_assessed(j.id, technician_id=t.id)
    # cost now
    facade.cost_and_mark_costed(j.id)
    return j.id

def test_costing_fails_unknown_part_code(facade):
    c = facade.register_customer(name="X", contact="x@x", username="xc", password="pw")
    e = facade.book_equipment(c.id, type="Phone", brand="Moto", serial="M-1", issue="Mic")
    t = facade.admin_add_technician(username="tekC", password="pw")
    j = facade.create_job(customer_id=c.id, equipment_id=e.id, technician_id=t.id)
    facade.add_task(j.id, description="Mystery Part", hours=1.0, labour_rate=200.0, part_code="X-404")
    facade.mark_assessed(j.id, technician_id=t.id)
    with pytest.raises(NotFoundError):
        facade.cost_and_mark_costed(j.id)

def test_outstanding_payment_ge_total_fails(facade):
    jid = _mk_ready_costed_job(facade)
    job = facade.repos.jobs.get(jid)
    with pytest.raises(BusinessRuleError):
        facade.pay(jid, OutstandingPaymentStrategy(tendered=job.total))
