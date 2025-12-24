import pytest
from user_display import UserStore


@pytest.fixture
def sample_users():
    return [
        {"id": i, "name": f"User{i}", "email": f"u{i}@x.com", "role": "User", "status": "Active", "join_date": "2023-01-01", "last_login": "2024-01-01"}
        for i in range(1, 1001)
    ]


@pytest.fixture
def big_users():
    return [
        {"id": i, "name": f"User{i}", "email": f"user{i}@example.com", "role": "User", "status": "Active", "join_date": "2023-01-01", "last_login": "2024-01-01"}
        for i in range(1, 50001)
    ]


@pytest.fixture
def store(sample_users):
    s = UserStore(sample_users)
    return s