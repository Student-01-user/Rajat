import pytest
from eddtech.domain.exceptions import AuthorizationError, BusinessRuleError
from eddtech.services.payment import FullPaymentStrategy

def _mk_assigned_job_with_task(facade):
    c = facade.register_customer(name="Ex C", contact="e@x", username="exc", password="pw")
    e = facade.book_equipment(c.id, type="PC", brand="Acer", serial="A-1", issue="Boot")
    t1 = facade.admin_add_technician(username="tekE1", password="pw")
    j = facade.create_job(customer_id=c.id, equipment_id=e.id, technician_id=t1.id)
    facade.add_task(j.id, description="Diag", hours=0.5, labour_rate=200.0)
    return c, e, t1, j

def test_assess_by_non_assigned_technician_fails(facade):
    c, e, t1, j = _mk_assigned_job_with_task(facade)
    t2 = facade.admin_add_technician(username="tekE2", password="pw")
    with pytest.raises(AuthorizationError):
        facade.mark_assessed(j.id, technician_id=t2.id)

def test_add_task_after_dispatch_fails(facade):
    c, e, t1, j = _mk_assigned_job_with_task(facade)
    # proper technician assesses then admin costs/ready/pays/dispatches
    facade.mark_assessed(j.id, technician_id=t1.id)
    facade.cost_and_mark_costed(j.id)
    facade.mark_ready(j.id)
    facade.pay(j.id, FullPaymentStrategy())
    facade.dispatch(j.id)
    with pytest.raises(BusinessRuleError):
        facade.add_task(j.id, description="Late task", hours=0.1, labour_rate=100.0)
