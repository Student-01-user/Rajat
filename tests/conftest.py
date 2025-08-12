import pytest
from eddtech.app.seed import build_facade_with_seed

@pytest.fixture
def facade():
    # a fresh, seeded system per test
    return build_facade_with_seed()

import pytest
@pytest.fixture(autouse=True, scope="module")
def _announce_module(request):
    print(f"\n--- Running {request.module.__file__} ---")

