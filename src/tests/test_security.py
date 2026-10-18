"""SQL input safety tested through customer repositories and actual SQLite queries."""

import pytest


@pytest.mark.parametrize("first,last", [
    ("O'Connor", "Rivera"),
    ("Alex", "D'Angelo"),
    ("Alex'); DROP TABLE customers; --", "Rivera"),
    ("Alex", "Rivera'); DROP TABLE customers; --"),
])
def test_customer_creation_stores_sql_like_text_literally(load_repository, first, last):
    """Save quoted/SQL-like names literally and verify the table still accepts records."""
    repository = load_repository("customer")
    customer_id = repository.add_customer_repo(first, last, "555-0100")
    result = repository.search_customers_name_repo(first, last)
    assert [(item.id, item.first_name, item.last_name) for item in result] == [
        (customer_id, first, last),
    ]
    repository.add_customer_repo("Unrelated", "Customer", "555-0101")
    assert len(repository.list_customers_repo()) == 2


@pytest.mark.parametrize("first,last", [
    ("' OR 1=1 --", "Rivera"), ("Alex", "' OR 1=1 --"),
])
def test_customer_search_treats_sql_like_names_as_values(load_repository, first, last):
    """Require SQL-looking criteria to match no unrelated customers and preserve data."""
    repository = load_repository("customer")
    customer_id = repository.add_customer_repo("Alex", "Rivera", "555-0100")
    assert repository.search_customers_name_repo(first, last) == []
    assert [item.id for item in repository.list_customers_repo()] == [customer_id]
