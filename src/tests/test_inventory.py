"""Inventory repository queries and service contracts without HTTP requests."""

import importlib
import inspect
import uuid

import pytest

from error_handling.error_main import ValidationError, WrongFieldError


def test_repository_lists_empty_inventory(load_repository):
    """Require an empty list when the real inventory table has no records."""
    assert load_repository("inventory").get_all_inventory_repo() == []


def test_repository_lists_multiple_items_in_id_order(db, load_repository):
    """Insert IDs in reverse order and require all parts sorted by their stored UUID."""
    from db_models import Inventory

    with db.Session.begin() as session:
        session.add_all([
            Inventory(id=uuid.UUID(int=2), part_name="Pad", part_number="P1", quantity=0),
            Inventory(id=uuid.UUID(int=1), part_name="Filter", part_number="P2", quantity=5),
        ])
    result = load_repository("inventory").get_all_inventory_repo()
    assert [(item.id, item.part_number, item.quantity) for item in result] == [
        (uuid.UUID(int=1), "P2", 5), (uuid.UUID(int=2), "P1", 0),
    ]


def test_inventory_service_lists_persisted_records(db, load_repository):
    """Check that the real service and repository return a committed inventory item."""
    from db_models import Inventory

    load_repository("inventory")
    service = importlib.import_module("services.inventory_service")
    with db.Session.begin() as session:
        session.add(Inventory(part_name="Pad", part_number="P1", quantity=2))
    assert [item.part_number for item in service.list_inventory_parts()] == ["P1"]


@pytest.mark.parametrize("name", ["", "   "])
def test_search_service_rejects_invalid_input(name, load_repository, monkeypatch):
    """Reject meaningless names before calling the repository or touching its query."""
    load_repository("inventory")
    service = importlib.import_module("services.inventory_service")

    def unexpected_search(*args, **kwargs):
        """Fail explicitly if validation lets an invalid name reach the repository."""
        pytest.fail("Invalid search criteria reached the inventory repository")

    monkeypatch.setattr(service, "search_inventory_parts_repo", unexpected_search)
    with pytest.raises(WrongFieldError):
        service.search_inventory_parts(name)


def test_search_service_returns_repository_results(monkeypatch, load_repository):
    """Verify the exact search argument and returned result using a recording fake."""
    load_repository("inventory")
    service = importlib.import_module("services.inventory_service")
    expected = [object()]
    received = []

    def search(name):
        """Record the requested name and return the sentinel search results."""
        received.append(name)
        return expected

    monkeypatch.setattr(service, "search_inventory_parts_repo", search)
    assert service.search_inventory_parts("Pad") is expected
    assert received == ["Pad"]


def test_search_service_and_repository_accept_same_arguments(load_repository):
    """Check the repository accepts the positional name passed by its real service.

    Search results are not asserted while the repository is a placeholder.
    Binding the argument still exposes the existing service/repository mismatch.
    """
    repository = load_repository("inventory")
    inspect.signature(repository.search_inventory_parts_repo).bind("Pad")


@pytest.mark.parametrize("quantity", [0, 1, 25])
def test_valid_inventory_quantity_round_trip(db, quantity):
    """Persist zero and positive stock and preserve the optional storage location."""
    from db_models import Inventory

    with db.Session.begin() as session:
        item = Inventory(part_name="Pad", part_number="P1", quantity=quantity, location="Shelf A")
        session.add(item)
        session.flush()
        item_id = item.id
    with db.Session() as session:
        item = session.get(Inventory, item_id)
        assert item.quantity == quantity
        assert item.location == "Shelf A"


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "uuid_string", "number", "both"])
def test_delete_inventory_commits_only_selected_part(db, load_repository, identifier, layer):
    from db_models import Inventory

    repository = load_repository("inventory")
    service = importlib.import_module("services.inventory_service")
    with db.Session.begin() as session:
        target = Inventory(part_name="Pad", part_number="P1", quantity=2)
        other = Inventory(part_name="Filter", part_number="P2", quantity=5)
        session.add_all([target, other])
        session.flush()
        target_id, other_id = target.id, other.id

    criteria = {
        "id": {"partId": target_id},
        "uuid_string": {"partId": f" {target_id} "},
        "number": {"partNum": " P1 "},
        "both": {"partId": target_id, "partNum": " P1 "},
    }[identifier]
    delete = repository.delete_inventory_repo if layer == "repository" else service.delete_inventory
    assert delete(**criteria) is None

    expected_error = ValidationError if "partId" in criteria else WrongFieldError
    with pytest.raises(expected_error):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(Inventory, target_id) is None
        assert session.get(Inventory, other_id).quantity == 5


@pytest.mark.parametrize("layer", ["repository", "service"])
def test_delete_inventory_rejects_mismatched_identifiers(db, load_repository, layer):
    from db_models import Inventory

    repository = load_repository("inventory")
    service = importlib.import_module("services.inventory_service")
    with db.Session.begin() as session:
        first = Inventory(part_name="Pad", part_number="P1", quantity=2)
        second = Inventory(part_name="Filter", part_number="P2", quantity=5)
        session.add_all([first, second])
        session.flush()
        first_id, second_id = first.id, second.id

    delete = repository.delete_inventory_repo if layer == "repository" else service.delete_inventory
    with pytest.raises(ValidationError):
        delete(partId=first_id, partNum="P2")

    with db.Session() as session:
        assert session.get(Inventory, first_id) is not None
        assert session.get(Inventory, second_id) is not None
