"""Customer repository and service contracts, persistence, addresses, and searches."""

import importlib
import uuid
import pytest
from sqlalchemy import select


def test_add_customer_returns_id_and_commits(db, load_repository):
    """Create a customer through the repository, require a UUID, and read back the
    submitted details in another session.
    """
    from db_models import Customer
    repository = load_repository("customer")
    customer_id = repository.add_customer_repo("Alex", "Rivera", "email@email.com", "555-0100")
    assert isinstance(customer_id, uuid.UUID)
    with db.Session() as session:
        customer = session.get(Customer, customer_id)
        assert (customer.first_name, customer.last_name, customer.email, customer.phone_number) == (
            "Alex", "Rivera", "email@email.com", "555-0100"
        )


def test_list_customers_empty(load_repository):
    """List customers from an empty database and require an empty list."""
    assert load_repository("customer").list_customers_repo() == []


def test_search_requires_both_names_to_match(load_repository):
    """Seed overlapping first and last names and check that exact-name repository search
    returns only the full match.
    """
    repository = load_repository("customer")
    expected = repository.add_customer_repo("Alex", "Rivera", "555-0100")
    repository.add_customer_repo("Alex", "Other", "555-0101")
    repository.add_customer_repo("Jamie", "Rivera", "555-0102")
    assert [customer.id for customer in repository.search_customers_name_repo("Alex", "Rivera")] == [expected]


def test_search_returns_all_same_name_customers_in_id_order(db, load_repository):
    """Create two customers sharing both names and check that search returns both IDs in
    ascending order.
    """
    from db_models import Customer
    repository = load_repository("customer")
    with db.Session.begin() as session:
        session.add_all([
            Customer(id=uuid.UUID(int=2), first_name="Alex", last_name="Rivera", phone_number="555-0100"),
            Customer(id=uuid.UUID(int=1), first_name="Alex", last_name="Rivera", phone_number="555-0101"),
        ])
    assert [customer.id for customer in repository.search_customers_name_repo("Alex", "Rivera")] == [
        uuid.UUID(int=1), uuid.UUID(int=2),
    ]


def test_customer_list_is_sorted_and_usable_after_session_closes(db, load_repository):
    """List two customers and access their IDs and names after the repository closes its
    session.
    """
    from db_models import Customer
    repository = load_repository("customer")
    with db.Session.begin() as session:
        session.add_all([
            Customer(id=uuid.UUID(int=2), first_name="Alex", last_name="Rivera", phone_number="555-0100"),
            Customer(id=uuid.UUID(int=1), first_name="Jamie", last_name="Rivera", phone_number="555-0101"),
        ])
    customers = repository.list_customers_repo()
    assert [customer.id for customer in customers] == [uuid.UUID(int=1), uuid.UUID(int=2)]
    assert {customer.first_name for customer in customers} == {"Alex", "Jamie"}


def test_customer_search_no_match(load_repository):
    """Search for nonexistent names after creating a different customer and require an
    empty list.
    """
    repository = load_repository("customer")
    repository.add_customer_repo("Alex", "Rivera", "555-0100")
    assert repository.search_customers_name_repo("Unknown", "Customer") == []


def test_customer_service_returns_created_id(db, load_repository):
    """Create a customer through the service and require a UUID that resolves to a stored
    customer.
    """
    from db_models import Customer
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = service.add_customer("Alex", "Rivera", "555-0100")
    assert isinstance(customer_id, uuid.UUID), "Return the ID instead of the result of print()"
    with db.Session() as session:
        assert session.get(Customer, customer_id) is not None


def test_customer_service_returns_search_results(load_repository):
    """Search for a saved customer through the service and require the matching record
    list.
    """
    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = repository.add_customer_repo("Alex", "Rivera", "555-0100")
    result = service.search_customers("Alex", "Rivera")
    assert result is not None, "Return records instead of printing them"
    assert [customer.id for customer in result] == [customer_id]


def test_customer_service_lists_records(load_repository):
    """Create a customer through the repository and check that the service lists its ID."""
    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = repository.add_customer_repo("Alex", "Rivera", "555-0100")
    assert [customer.id for customer in service.list_customers()] == [customer_id]


@pytest.mark.parametrize("first,last", [("", ""), ("   ", "   ")])
def test_customer_search_rejects_no_meaningful_criteria(first, last, load_repository):
    """Require ValueError when both string search criteria are empty or whitespace-only."""
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    with pytest.raises(ValueError):
        service.search_customers(first, last)


@pytest.mark.parametrize("first,last,phone", [
    ("", "Rivera", "555-0100"), ("   ", "Rivera", "555-0100"),
    ("Alex", "", "555-0100"), ("Alex", "Rivera", ""),
])
def test_customer_service_rejects_blank_required_values(first, last, phone, db, load_repository):
    """Submit blank required customer details to the service; require ValueError and no
    persisted customer.
    """
    from db_models import Customer
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    with pytest.raises(ValueError):
        service.add_customer(first, last, phone)
    with db.Session() as session:
        assert session.scalars(select(Customer)).all() == []


def test_address_round_trip_and_customer_delete_cascade(db):
    """Reload an address, preserve its leading-zero postal code and optional second line,
    then check that deleting its customer deletes the address.
    """
    from db_models import Customer, Customer_Address
    with db.Session.begin() as session:
        customer = Customer(first_name="Alex", last_name="Rivera", phone_number="555-0100")
        address = Customer_Address(address_line_1="1 Main St", city="Denver",
                    state_province="CO", postal_code="08021", county="Denver", customer=customer)
        session.add(customer)
        session.flush()
        customer_id, address_id = customer.id, address.id
    with db.Session.begin() as session:
        customer = session.get(Customer, customer_id)
        assert customer.addresses[0].postal_code == "08021", "Leading zero must survive"
        assert customer.addresses[0].address_line_2 is None
        session.delete(customer)
    with db.Session() as session:
        assert session.get(Customer_Address, address_id) is None


def test_removing_address_from_customer_deletes_orphan(db):
    """Remove an address from a customer's collection and check that the address disappears
    while the customer remains.
    """
    from db_models import Customer, Customer_Address
    with db.Session.begin() as session:
        customer = Customer(first_name="Alex", last_name="Rivera", phone_number="555-0100")
        address = Customer_Address(address_line_1="1 Main St", city="Denver",
                    state_province="CO", postal_code="80201", county="Denver", customer=customer)
        session.add(customer)
        session.flush()
        customer_id, address_id = customer.id, address.id
    with db.Session.begin() as session:
        # Keep the owner alive while its collection fires ORM back-reference events.
        customer = session.get(Customer, customer_id)
        customer.addresses.clear()
    with db.Session() as session:
        assert session.get(Customer, customer_id) is not None
        assert session.get(Customer_Address, address_id) is None
