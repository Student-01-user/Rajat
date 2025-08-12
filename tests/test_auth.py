import pytest
from eddtech.domain.exceptions import NotFoundError

def test_admin_login_success(facade):
    u = facade.login("Admin", "Admin01")
    assert u.is_admin()

def test_unknown_user_login_fails(facade):
    with pytest.raises(NotFoundError):
        facade.login("ghost", "nopass")
