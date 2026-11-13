"""Customer repository and service contracts, persistence, addresses, and searches."""

import importlib
import uuid

import pytest
from sqlalchemy import select

from error_handling.error_main import WrongFieldError


def test_add_customer_returns_id_and_commits(db, load_repository):
    """Create a customer through the repository, require a UUID, and read back the
    submitted details in another session.
    """
    from db_models import Customer
    repository = load_repository("customer")
    customer_id = repository.add_customer_repo("Alex", "Rivera", "email@email.com", "555-0100", 
                                                "1234 Cool Rd","Springs", "Colorado", "80907" )
    assert isinstance(customer_id, uuid.UUID)
    with db.Session() as session:
        customer = session.get(Customer, customer_id)
        assert (customer.first_name, customer.last_name, customer.email, customer.phone_number,
                customer.street_address, customer.city, customer.state, customer.zip_code) == (
            "Alex", "Rivera", "email@email.com", "555-0100", 
            "1234 Cool Rd","Springs", "Colorado", "80907"
        )


def test_list_customers_empty(load_repository):
    """List customers from an empty database and require an empty list."""
    assert load_repository("customer").list_customers_repo() == []


def test_search_requires_both_names_to_match(load_repository):
    """Seed overlapping first and last names and check that exact-name repository search
    returns only the full match.
    """
    repository = load_repository("customer")
    expected = repository.add_customer_repo("Alex", "Rivera", "email@email.com", "555-0100", "1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    repository.add_customer_repo("Alex", "Other", "email1@email.com", "555-0100", "1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    repository.add_customer_repo("Jamie", "Rivera", "email2@email.com", "555-0100", "1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    assert [customer.id for customer in repository.search_customers_repo("Alex", "Rivera")] == [expected]


def test_search_returns_all_same_name_customers_in_id_order(db, load_repository):
    """Create two customers sharing both names and check that search returns both IDs in
    ascending order.
    """
    from db_models import Customer
    repository = load_repository("customer")
    with db.Session.begin() as session:
        session.add_all([
            Customer(id=uuid.UUID(int=2), first_name="Alex", last_name="Rivera", email="email@email.com", phone_number="555-0100", 
                    street_address="1234 Cool Rd", city= "Colorado Springs", state="Colorado",zip_code= "80907"),
            Customer(id=uuid.UUID(int=1), first_name="Alex", last_name="Rivera",email="email1@email.com", phone_number="555-0100", 
                    street_address="1234 Cool Rd", city= "Colorado Springs", state="Colorado",zip_code= "80907"),
        ])
    assert [customer.id for customer in repository.search_customers_repo(firstName="Alex", lastName="Rivera")] == [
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
            Customer(id=uuid.UUID(int=2), first_name="Alex", last_name="Rivera", email="email@email.com", phone_number="555-0100",street_address="1234 Cool Rd", city= "Colorado Springs", state="Colorado",zip_code= "80907"),
            Customer(id=uuid.UUID(int=1), first_name="Jamie", last_name="Rivera", email="email1@email.com", phone_number="555-0101",street_address="1234 Cool Rd", city= "Colorado Springs", state="Colorado",zip_code= "80907"),
        ])
    customers = repository.list_customers_repo()
    assert [customer.id for customer in customers] == [uuid.UUID(int=1), uuid.UUID(int=2)]
    assert {customer.first_name for customer in customers} == {"Alex", "Jamie"}


def test_customer_search_no_match(load_repository):
    """Search for nonexistent names after creating a different customer and require an
    empty list.
    """
    repository = load_repository("customer")
    repository.add_customer_repo("Alex", "Rivera","email@email.com", "555-0100","1234 Cool Rd", "Colorado Springs","Colorado", "80907")
    assert repository.search_customers_repo("Unknown", "Customer") == []


def test_customer_service_returns_created_id(db, load_repository):
    """Create a customer through the service and require a UUID that resolves to a stored
    customer.
    """
    from db_models import Customer
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = service.add_customer("Alex", "Rivera","email@email.com", "555-0100","1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    assert isinstance(customer_id, uuid.UUID), "Return the ID instead of the result of print()"
    with db.Session() as session:
        assert session.get(Customer, customer_id) is not None


def test_customer_service_returns_search_results(load_repository):
    """Search for a saved customer through the service and require the matching record
    list.
    """
    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = repository.add_customer_repo("Alex", "Rivera","email@email.com", "555-0100", "1234 Cool Rd",  "Colorado Springs", "Colorado", "80907")
    result = service.search_customers("Alex", "Rivera")
    assert result is not None, "Return records instead of printing them"
    assert [customer.id for customer in result] == [customer_id]


def test_customer_service_lists_records(load_repository):
    """Create a customer through the repository and check that the service lists its ID."""
    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = repository.add_customer_repo("Alex", "Rivera","email@email.com", "555-0100","1234 Cool Rd",  "Colorado Springs", "Colorado", "80907")
    assert [customer.id for customer in service.list_customers()] == [customer_id]


@pytest.mark.parametrize("first,last", [("", ""), ("   ", "   ")])
def test_customer_search_rejects_no_meaningful_criteria(first, last, load_repository):
    """Require ValueError when both string search criteria are empty or whitespace-only."""
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    with pytest.raises(WrongFieldError):
        service.search_customers(first, last)


@pytest.mark.parametrize("first,last,email,phone_number, street, city,state,zip", [
    ("", "Rivera", "email@email.com", "555-0100","1234 Cool Rd", "Colorado Springs", "Colorado", "80907"),
    ("Alex", "", "email@email.com", "555-0100","1234 Cool Rd", "Colorado Springs", "Colorado", "80907"),
    ("Alex", "Rivera", "", "555-0100","1234 Cool Rd", "Colorado Springs", "Colorado", "80907"),
    ("Alex", "Rivera", "email@email.com","","1234 Cool Rd", "Colorado Springs", "Colorado", "80907"),
    ("Alex", "Rivera", "email@email.com", "555-0100","", "Colorado Springs", "Colorado", "80907"),
    ("Alex", "Rivera", "email@email.com", "555-0100","1234 Cool Rd", "", "Colorado", "80907"),
    ("Alex", "Rivera", "email@email.com", "555-0100","1234 Cool Rd", "Colorado Springs", "", "80907"),
    ("Alex", "Rivera", "email@email.com", "555-0100","1234 Cool Rd", "Colorado Springs", "Colorado", "")
])
def test_customer_service_rejects_blank_required_values(first, last, email, phone_number,street,city,state,zip, db, load_repository):
    """Submit blank required customer details to the service; require ValueError and no
    persisted customer.
    """
    from db_models import Customer
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    with pytest.raises(WrongFieldError):
        service.add_customer(first, last, email, phone_number,street,city,state,zip)
    with db.Session() as session:
        assert session.scalars(select(Customer)).all() == []

