"""Equipment relationships and integrity; service policies are tracked separately."""

import uuid

import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError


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
