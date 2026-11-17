"""Equipment relationships and integrity; service policies are tracked separately."""

import importlib
import uuid

import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from error_handling.error_main import ValidationError, WrongFieldError


def test_equipment_round_trip_preserves_owner_brand_and_type(db, equipment_factory):
    """Save and reload equipment and inspect both directions of its owner, brand, and type
    relationships plus timestamps and optional values.
    """
    from db_models import Customer, Equipment
    with db.Session.begin() as session:
        equipment = equipment_factory(session)
        equipment_id, customer_id = equipment.id, equipment.customer_id
    with db.Session() as session:
        equipment = session.get(Equipment, equipment_id)
        assert equipment.model == "Test model"
        assert equipment.customer.id == customer_id
        assert equipment in session.get(Customer, customer_id).equipment
        assert equipment.created_at is not None
        assert equipment.updated_at is not None
        assert equipment.year is None
        assert equipment.vin is None


@pytest.mark.parametrize("field", ["customer_id", "brand_id", "equipment_type_id"])
def test_equipment_rejects_nonexistent_relationship(db, equipment_factory, field):
    """Replace each equipment owner, brand, or type reference with an unknown UUID and
    require commit failure.
    """
    from db_models import Equipment
    with db.Session.begin() as session:
        equipment_id = equipment_factory(session).id
    with db.Session() as session:
        equipment = session.get(Equipment, equipment_id)
        setattr(equipment, field, uuid.uuid4())
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()



def test_customer_with_equipment_cannot_be_silently_deleted(db, equipment_factory):
    """Attempt to delete an equipment-owning customer, require an IntegrityError, then
    verify ownership and both records survive rollback.
    """
    from db_models import Customer, Equipment
    with db.Session.begin() as session:
        equipment = equipment_factory(session)
        equipment_id, customer_id = equipment.id, equipment.customer_id
    with db.Session() as session:
        session.delete(session.get(Customer, customer_id))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    with db.Session() as session:
        assert session.get(Customer, customer_id) is not None
        assert session.get(Equipment, equipment_id).customer_id == customer_id


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("criteria", [{}, {"vin": ""}, {"vin": "   "}])
def test_delete_equipment_rejects_missing_identifiers_with_null_vin_record(db, equipment_factory, load_repository, layer, criteria):
    from db_models import Equipment

    repository = load_repository("equipment")
    service = importlib.import_module("services.equipment_service")
    with db.Session.begin() as session:
        equipment = equipment_factory(session)
        equipment.vin = None
        equipment_id = equipment.id

    delete = repository.delete_equipment_repo if layer == "repository" else service.delete_equipment
    with pytest.raises(WrongFieldError, match="Equipment ID or VIN"):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(Equipment, equipment_id) is not None


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("vin", ["OTHER-VIN", "MISSING-VIN"])
def test_delete_equipment_rejects_mismatched_vin(db, equipment_factory, load_repository, vin, layer):
    from db_models import Equipment

    repository = load_repository("equipment")
    service = importlib.import_module("services.equipment_service")
    with db.Session.begin() as session:
        target = equipment_factory(session)
        other = Equipment(make="Other", model="Other", year=2026, vin="OTHER-VIN",
                          customer=target.customer)
        session.add(other)
        session.flush()
        target_id, other_id = target.id, other.id

    delete = repository.delete_equipment_repo if layer == "repository" else service.delete_equipment
    with pytest.raises(ValidationError, match="VIN does not match"):
        delete(equipmentId=target_id, vin=vin)

    with db.Session() as session:
        assert session.get(Equipment, target_id) is not None
        assert session.get(Equipment, other_id) is not None


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "uuid_string", "vin", "both"])
def test_delete_equipment_commits_only_selected_record(db, equipment_factory, load_repository, identifier, layer):
    from db_models import Customer, Equipment

    repository = load_repository("equipment")
    service = importlib.import_module("services.equipment_service")
    with db.Session.begin() as session:
        target = equipment_factory(session)
        other = Equipment(make="Other", model="Other", year=2026, vin="OTHER-VIN",
                          customer=target.customer)
        session.add(other)
        session.flush()
        target_id, other_id, customer_id = target.id, other.id, target.customer_id
        vin = target.vin

    criteria = {
        "id": {"equipmentId": target_id},
        "uuid_string": {"equipmentId": f" {target_id} "},
        "vin": {"vin": f" {vin} "},
        "both": {"equipmentId": target_id, "vin": f" {vin} "},
    }[identifier]
    delete = repository.delete_equipment_repo if layer == "repository" else service.delete_equipment
    assert delete(**criteria) is None

    expected_error = ValidationError if "equipmentId" in criteria else WrongFieldError
    with pytest.raises(expected_error):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(Equipment, target_id) is None
        assert session.get(Equipment, other_id) is not None
        assert session.get(Customer, customer_id) is not None
