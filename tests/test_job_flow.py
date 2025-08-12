import pytest
from eddtech.domain.exceptions import BusinessRuleError
from eddtech.services.payment import FullPaymentStrategy

def _mk_customer_equipment(facade):
    c = facade.register_customer(name="Reg C", contact="r@x", username="regc", password="pw")
    e = facade.book_equipment(c.id, type="Laptop", brand="HP", serial="HP-1", issue="Won't start")
    return c, e

def _mk_technician(facade):
    return facade.admin_add_technician(username="tek", password="tpw", skills=["mainboard"])

def test_full_lifecycle_happy_path(facade):
    c, e = _mk_customer_equipment(facade)
    t = _mk_technician(facade)
    j = facade.create_job(customer_id=c.id, equipment_id=e.id, technician_id=t.id)
    # technician adds tasks
    facade.add_task(j.id, description="Diag", hours=0.5, labour_rate=300.0)
    facade.add_task(j.id, description="Battery replace", hours=1.0, labour_rate=500.0, part_code=facade.list_parts()[1].code)
    # assessed by assigned technician
    facade.mark_assessed(j.id, technician_id=t.id)
    # admin costs and marks READY
    facade.cost_and_mark_costed(j.id)
    facade.mark_ready(j.id)
    # full payment + dispatch
    facade.pay(j.id, FullPaymentStrategy())
    facade.dispatch(j.id)
    jj = facade.repos.jobs.get(j.id)
    assert jj.status.value == "DISPATCHED" and jj.paid_in_full is True

def test_cost_before_assessment_fails(facade):
    c, e = _mk_customer_equipment(facade)
    t = _mk_technician(facade)
    j = facade.create_job(customer_id=c.id, equipment_id=e.id, technician_id=t.id)
    # even with a task, assessment required
    facade.add_task(j.id, description="Quick check", hours=0.25, labour_rate=200.0)
    with pytest.raises(BusinessRuleError):
        facade.cost_and_mark_costed(j.id)
