"""Customer repository and service contracts, persistence, addresses, and searches."""

import importlib
import uuid

import pytest
from sqlalchemy import select

from error_handling.error_main import ValidationError, WrongFieldError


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


def test_filter_requires_both_names_to_match(load_repository):
    """Seed overlapping first and last names and check that exact-name repository filtering
    returns only the full match.
    """
    repository = load_repository("customer")
    expected = repository.add_customer_repo("Alex", "Rivera", "email@email.com", "555-0100", "1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    repository.add_customer_repo("Alex", "Other", "email1@email.com", "555-0100", "1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    repository.add_customer_repo("Jamie", "Rivera", "email2@email.com", "555-0100", "1234 Cool Rd", "Colorado Springs", "Colorado", "80907")
    assert [customer.id for customer in repository.filter_customers_repo("Alex", "Rivera")] == [expected]


def test_filter_returns_all_same_name_customers_in_id_order(db, load_repository):
    """Create two customers sharing both names and check that filtering returns both IDs in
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
    assert [customer.id for customer in repository.filter_customers_repo(firstName="Alex", lastName="Rivera")] == [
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
    assert repository.search_customers_repo("Unknown Customer") == []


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


@pytest.mark.parametrize("function_name,criteria", [
    ("filter_customers", {"first_name": "Alex", "last_name": "Rivera"}),
    ("search_customer", {"term": "Alex Rivera"}),
])
def test_customer_service_returns_matching_results(load_repository, function_name, criteria):
    """Filter or search for a saved customer and require the matching record
    list.
    """
    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = repository.add_customer_repo("Alex", "Rivera","email@email.com", "555-0100", "1234 Cool Rd",  "Colorado Springs", "Colorado", "80907")
    result = getattr(service, function_name)(**criteria)
    assert result is not None, "Return records instead of printing them"
    assert [customer.id for customer in result] == [customer_id]


def test_customer_service_lists_records(load_repository):
    """Create a customer through the repository and check that the service lists its ID."""
    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    customer_id = repository.add_customer_repo("Alex", "Rivera","email@email.com", "555-0100","1234 Cool Rd",  "Colorado Springs", "Colorado", "80907")
    assert [customer.id for customer in service.list_customers()] == [customer_id]


@pytest.mark.parametrize("function_name,criteria", [
    ("filter_customers", {"first_name": "", "last_name": ""}),
    ("filter_customers", {"first_name": "   ", "last_name": "   "}),
    ("search_customer", {"term": None}),
    ("search_customer", {"term": ""}),
    ("search_customer", {"term": "   "}),
])
def test_customer_service_rejects_no_meaningful_criteria(function_name, criteria, load_repository):
    """Require WrongFieldError when filter criteria or the search term are blank."""
    load_repository("customer")
    service = importlib.import_module("services.customer_service")
    with pytest.raises(WrongFieldError):
        getattr(service, function_name)(**criteria)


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


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "uuid_string", "email", "both"])
def test_delete_customer_commits_only_selected_record(db, load_repository, layer, identifier):
    from db_models import Customer

    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    target_id = repository.add_customer_repo("Alex", "Rivera", "alex@example.test", "555-0100",
                                             "1 Main St", "Denver", "CO", "80201")
    other_id = repository.add_customer_repo("Sam", "Rivera", "sam@example.test", "555-0101",
                                            "2 Main St", "Denver", "CO", "80201")
    criteria = {
        "id": {"customerId": target_id},
        "uuid_string": {"customerId": f" {target_id} "},
        "email": {"customerEmail": " alex@example.test "},
        "both": {"customerId": target_id, "customerEmail": " alex@example.test "},
    }[identifier]
    delete = repository.delete_customer_repo if layer == "repository" else service.delete_customer
    assert delete(**criteria) is None

    with db.Session() as session:
        assert session.get(Customer, target_id) is None
        assert session.get(Customer, other_id).email == "sam@example.test"

    # Repeating the request must report a missing record and leave the other customer intact.
    expected_error = ValidationError if "customerId" in criteria else WrongFieldError
    with pytest.raises(expected_error):
        delete(**criteria)
    with db.Session() as session:
        assert session.get(Customer, other_id) is not None


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("email", ["sam@example.test", "missing@example.test"])
def test_delete_customer_rejects_mismatched_email(db, load_repository, layer, email):
    from db_models import Customer

    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    target_id = repository.add_customer_repo("Alex", "Rivera", "alex@example.test", "555-0100",
                                             "1 Main St", "Denver", "CO", "80201")
    other_id = repository.add_customer_repo("Sam", "Rivera", "sam@example.test", "555-0101",
                                            "2 Main St", "Denver", "CO", "80201")
    delete = repository.delete_customer_repo if layer == "repository" else service.delete_customer
    with pytest.raises(ValidationError, match="email does not match"):
        delete(customerId=target_id, customerEmail=email)

    with db.Session() as session:
        assert session.get(Customer, target_id) is not None
        assert session.get(Customer, other_id) is not None


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "email", "both"])
def test_delete_customer_with_equipment_is_rejected(db, equipment_factory, load_repository, layer, identifier):
    from db_models import Customer, Equipment

    repository = load_repository("customer")
    service = importlib.import_module("services.customer_service")
    with db.Session.begin() as session:
        equipment = equipment_factory(session)
        customer_id, equipment_id, email = equipment.customer_id, equipment.id, equipment.customer.email

    criteria = {
        "id": {"customerId": customer_id},
        "email": {"customerEmail": email},
        "both": {"customerId": customer_id, "customerEmail": email},
    }[identifier]
    delete = repository.delete_customer_repo if layer == "repository" else service.delete_customer
    with pytest.raises(ValidationError, match="linked Equipment"):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(Customer, customer_id).is_active is True
        assert session.get(Equipment, equipment_id).customer_id == customer_id

