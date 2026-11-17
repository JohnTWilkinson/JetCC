"""Work-order persistence, enum values, associations, searches, and history."""

import importlib
import uuid

import pytest
from sqlalchemy.exc import IntegrityError

from error_handling.error_main import ValidationError


@pytest.fixture
def order_factory(equipment_factory):
    """Return a factory that creates a work order with valid equipment and a creator."""
    from db_models import User, WorkOrder
    def create(session, suffix="one", **overrides):
        """Add and flush a work order and its dependencies, applying any supplied status or
        priority overrides.
        """
        equipment = equipment_factory(session)
        creator = User(first_name="Alex", last_name="Advisor", username="advisor-" + suffix,
                        password_hash="not-a-real-credential")
        order = WorkOrder(equipment=equipment, created_by=creator,
                          customer_complaint="Engine makes a noise", **overrides)
        session.add(order)
        session.flush()
        return order
    return create


def test_work_order_defaults_and_relationships(db, order_factory):
    """Reload a new work order and check default status/priority, creator/equipment back-
    references, creation time, and unset future-event fields.
    """
    from db_models import WorkOrder
    from db_models.enum_models import PriorityLevel, WorkOrderStatus
    with db.Session.begin() as session:
        order_id = order_factory(session).id
    with db.Session() as session:
        order = session.get(WorkOrder, order_id)
        assert order.status == WorkOrderStatus.NOT_STARTED
        assert order.priority == PriorityLevel.STANDARD
        assert order in order.equipment.work_orders
        assert order in order.created_by.work_orders_created
        assert order.created_at is not None
        assert all(getattr(order, field) is None for field in (
            "approved_at", "last_worked_at", "ready_for_pickup_at", "closed_at",
            "diagnosis", "repair_notes",
        ))


@pytest.mark.parametrize("status", [
    "PENDING_APPROVAL", "NOT_STARTED", "IN_PROGRESS", "AWAITING_PARTS", "REPAIR_COMPLETE",
    "AWAITING_CUSTOMER_PICKUP", "AWAITING_CUSTOMER_DELIVERY", "INVOICED", "CLOSED_OUT",
])
def test_status_round_trip(db, order_factory, status):
    """Create and reload a work order for each of the nine supported status enum values."""
    from db_models import WorkOrder
    from db_models.enum_models import WorkOrderStatus
    with db.Session.begin() as session:
        order_id = order_factory(session, status=WorkOrderStatus[status]).id
    with db.Session() as session:
        assert session.get(WorkOrder, order_id).status == WorkOrderStatus[status]


@pytest.mark.parametrize("priority", ["IMMEDIATE", "HIGH", "STANDARD", "LOW"])
def test_priority_round_trip(db, order_factory, priority):
    """Create and reload work orders with Immediate, High, Standard, and Low priority."""
    from db_models import WorkOrder
    from db_models.enum_models import PriorityLevel
    with db.Session.begin() as session:
        order_id = order_factory(session, priority=PriorityLevel[priority]).id
    with db.Session() as session:
        assert session.get(WorkOrder, order_id).priority == PriorityLevel[priority]


@pytest.mark.parametrize("field", ["equipment_id", "created_by_id"])
def test_nonexistent_order_relationship_is_rejected(db, order_factory, field):
    """Replace a work order's equipment or creator ID with an unknown UUID and require
    commit failure.
    """
    from db_models import WorkOrder
    with db.Session.begin() as session:
        order_id = order_factory(session).id
    with db.Session() as session:
        setattr(session.get(WorkOrder, order_id), field, uuid.uuid4())
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_work_order_requires_complaint(db, order_factory):
    """Set a saved work order's complaint to None and require an IntegrityError."""
    from db_models import WorkOrder
    with db.Session.begin() as session:
        order_id = order_factory(session).id
    with db.Session() as session:
        session.get(WorkOrder, order_id).customer_complaint = None
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_repository_search_excludes_unrelated_equipment(db, order_factory, load_repository):
    """Save two orders for one equipment record and another unrelated order; require only
    the two matching orders in ID order.
    """
    from db_models import Equipment, WorkOrder
    repository = load_repository("work_order")
    with db.Session.begin() as session:
        order = order_factory(session)
        second = WorkOrder(equipment=order.equipment, created_by=order.created_by,
                            customer_complaint="Another complaint")
        session.add(second)
        session.flush()
        expected = sorted([order.id, second.id])
        equipment_id = order.equipment_id
        order_factory(session, suffix="unrelated")
    with db.Session() as session:
        equipment = session.get(Equipment, equipment_id)
        assert [order.id for order in repository.search_work_orders_repo(equipment)] == expected


def test_repository_search_with_no_orders_returns_empty(db, equipment_factory, load_repository):
    """Search for an existing equipment record with no orders and require an empty list."""
    from db_models import Equipment
    repository = load_repository("work_order")
    with db.Session.begin() as session:
        equipment_id = equipment_factory(session).id
    with db.Session() as session:
        equipment = session.get(Equipment, equipment_id)
        assert repository.search_work_orders_repo(equipment) == []


def test_equipment_with_work_history_cannot_be_silently_deleted(db, order_factory):
    """Attempt to delete equipment with a work order, require an IntegrityError, and verify
    the order's equipment reference survives rollback.
    """
    from db_models import Equipment, WorkOrder
    with db.Session.begin() as session:
        order = order_factory(session)
        order_id, equipment_id = order.id, order.equipment_id
    with db.Session() as session:
        session.delete(session.get(Equipment, equipment_id))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    with db.Session() as session:
        assert session.get(WorkOrder, order_id).equipment_id == equipment_id


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("as_string", [False, True])
def test_delete_work_order_preserves_equipment_creator_and_other_orders(db, order_factory, load_repository, as_string, layer):
    from db_models import Customer, Equipment, User, WorkOrder

    repository = load_repository("work_order")
    service = importlib.import_module("services.work_order_service")
    with db.Session.begin() as session:
        target = order_factory(session)
        other = WorkOrder(equipment=target.equipment, created_by=target.created_by,
                          customer_complaint="Another complaint")
        session.add(other)
        session.flush()
        target_id, other_id = target.id, other.id
        equipment_id, creator_id = target.equipment_id, target.created_by_id
        customer_id = target.equipment.customer_id

    identifier = f" {target_id} " if as_string else target_id
    delete = repository.delete_work_order_repo if layer == "repository" else service.delete_work_order
    assert delete(workOrderId=identifier) is None

    with pytest.raises(ValidationError):
        delete(workOrderId=identifier)

    with db.Session() as session:
        assert session.get(WorkOrder, target_id) is None
        assert session.get(WorkOrder, other_id) is not None
        assert session.get(Equipment, equipment_id) is not None
        assert session.get(User, creator_id) is not None
        assert session.get(Customer, customer_id) is not None


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "username", "both"])
def test_delete_user_with_work_orders_is_rejected(db, order_factory, load_repository, identifier, layer):
    from db_models import User, WorkOrder

    repository = load_repository("users")
    service = importlib.import_module("services.users_service")
    with db.Session.begin() as session:
        order = order_factory(session)
        order_id, creator_id = order.id, order.created_by_id
        username = order.created_by.username

    id_field = "id" if layer == "repository" else "userId"
    criteria = {
        "id": {id_field: creator_id},
        "username": {"username": username},
        "both": {id_field: creator_id, "username": username},
    }[identifier]
    delete = repository.delete_user_repo if layer == "repository" else service.delete_user
    with pytest.raises(ValidationError, match="linked work orders"):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(User, creator_id).is_active is True
        assert session.get(WorkOrder, order_id).created_by_id == creator_id


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "vin", "both"])
def test_delete_equipment_with_work_orders_is_rejected(db, order_factory, load_repository, identifier, layer):
    from db_models import Equipment, WorkOrder

    repository = load_repository("equipment")
    service = importlib.import_module("services.equipment_service")
    with db.Session.begin() as session:
        order = order_factory(session)
        order_id, equipment_id, vin = order.id, order.equipment_id, order.equipment.vin

    criteria = {
        "id": {"equipmentId": equipment_id},
        "vin": {"vin": vin},
        "both": {"equipmentId": equipment_id, "vin": vin},
    }[identifier]
    delete = repository.delete_equipment_repo if layer == "repository" else service.delete_equipment
    with pytest.raises(ValidationError, match="Cannot delete equipment with linked work orders"):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(Equipment, equipment_id) is not None
        assert session.get(WorkOrder, order_id).equipment_id == equipment_id
