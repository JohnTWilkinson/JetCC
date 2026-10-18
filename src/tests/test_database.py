"""Real SQLite constraints, initialization, configuration, and recovery."""

import uuid
import pytest
from sqlalchemy import inspect, select
from sqlalchemy.exc import IntegrityError

EXPECTED_TABLES = {
    "brands", "customers", "customer_addresses", "equipment", "equipment_types",
    "users", "user_roles", "inventory_items", "work_orders", "brand_type_table",
    "role_user_table",
}


def test_initialization_creates_all_tables(database_module):
    """Initialize a fresh database and compare its actual table names with every required
    model and association table.
    """
    database_module.init_db()
    assert EXPECTED_TABLES <= set(inspect(database_module.engine).get_table_names())


def test_initialization_preserves_existing_data(db):
    """Save a customer, initialize the schema again, and check that the same customer
    survives.
    """
    from DB_Models import Customer
    with db.Session.begin() as session:
        customer = Customer(first_name="Alex", last_name="Rivera", phone_number="555-0100")
        session.add(customer)
        session.flush()
        customer_id = customer.id
    db.init_db()
    with db.Session() as session:
        assert session.get(Customer, customer_id).first_name == "Alex"


def test_database_url_uses_isolated_configuration(database_module, tmp_path):
    """Check that the real engine uses the shop.db path provided through the test
    DATABASE_URL.
    """
    assert database_module.engine.url.database == (tmp_path / "shop.db").as_posix()


def test_foreign_keys_enabled_on_independent_connections(db):
    """Open two simultaneous connections and require SQLite foreign-key enforcement on
    both.
    """
    with db.engine.connect() as first, db.engine.connect() as second:
        assert first.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
        assert second.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


@pytest.mark.parametrize("model_name,values", [
    ("Customer", dict(first_name=None, last_name="Rivera", phone_number="555-0100")),
    ("Customer", dict(first_name="Alex", last_name=None, phone_number="555-0100")),
    ("Customer", dict(first_name="Alex", last_name="Rivera", phone_number=None)),
    ("Inventory", dict(part_name=None, part_number="P1", quantity=0)),
    ("Inventory", dict(part_name="Pad", part_number=None, quantity=0)),
    ("Inventory", dict(part_name="Pad", part_number="P1", quantity=None)),
    ("User", dict(first_name="Alex", last_name="Rivera", username=None, password_hash="hash")),
    ("User", dict(first_name="Alex", last_name="Rivera", username="alex", password_hash=None)),
])
def test_required_fields_reject_null(db, model_name, values):
    """Try null required customer, inventory, and user fields and require an IntegrityError
    on commit.
    """
    import DB_Models
    model = getattr(DB_Models, model_name)
    with db.Session() as session:
        session.add(model(**values))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


@pytest.mark.parametrize("model_name,values", [
    ("Brand", dict(name="Unique brand")),
    ("UserRole", dict(role_name="Administrator")),
    ("Inventory", dict(part_name="Pad", part_number="UNIQUE", quantity=1)),
    ("User", dict(first_name="Alex", last_name="Rivera", username="unique", password_hash="hash")),
])
def test_unique_values_rejected(db, model_name, values):
    """Commit a record, then attempt a duplicate brand name, role name, part number, or
    username in a second transaction.
    """
    import DB_Models
    model = getattr(DB_Models, model_name)
    with db.Session.begin() as session:
        session.add(model(**values))
    with db.Session() as session:
        session.add(model(**values))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_negative_quantity_rejected(db):
    """Attempt to commit an inventory quantity of -1 and require an IntegrityError."""
    from DB_Models import Inventory
    with db.Session() as session:
        session.add(Inventory(part_name="Pad", part_number="P1", quantity=-1))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_nonexistent_customer_rejected_for_address(db):
    """Attempt to save an address referencing an unknown customer UUID and require an
    IntegrityError.
    """
    from DB_Models import Customer_Address
    with db.Session() as session:
        session.add(Customer_Address(customer_id=uuid.uuid4(), address_line_1="1 Main St",
                    city="Denver", state_province="CO", postal_code="80201", county="Denver"))
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_failed_transaction_rolls_back_all_records_and_recovers(db):
    """Save valid and invalid inventory together, roll back the failed commit, then
    successfully save and reload a replacement record.
    """
    from DB_Models import Inventory
    with db.Session() as session:
        session.add_all([
            Inventory(part_name="Valid", part_number="P1", quantity=2),
            Inventory(part_name="Invalid", part_number="P2", quantity=-1),
        ])
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
        assert session.scalars(select(Inventory)).all() == []
        session.add(Inventory(part_name="Recovered", part_number="P1", quantity=3))
        session.commit()
    with db.Session() as session:
        assert session.scalars(select(Inventory.part_name)).all() == ["Recovered"]


def test_created_customer_has_uuid_and_timestamps(db):
    """Commit and reload a customer and check its UUID, creation timestamp, and update
    timestamp.
    """
    from DB_Models import Customer
    with db.Session.begin() as session:
        customer = Customer(first_name="Alex", last_name="Rivera", phone_number="555-0100")
        session.add(customer)
        session.flush()
        customer_id = customer.id
    with db.Session() as session:
        customer = session.get(Customer, customer_id)
        assert isinstance(customer.id, uuid.UUID)
        assert customer.created_on is not None
        assert customer.updated_on is not None


def test_customer_update_refreshes_update_time_preserving_creation(db):
    """Seed old timestamps, update a customer's phone, and require an advanced update time
    with unchanged creation time.
    """
    from datetime import datetime
    from DB_Models import Customer
    old = datetime(2000, 1, 1)
    with db.Session.begin() as session:
        customer = Customer(first_name="Alex", last_name="Rivera", phone_number="555-0100",
                            created_on=old, updated_on=old)
        session.add(customer)
        session.flush()
        customer_id = customer.id
    with db.Session.begin() as session:
        session.get(Customer, customer_id).phone_number = "555-0101"
    with db.Session() as session:
        customer = session.get(Customer, customer_id)
        assert customer.created_on == old
        assert customer.updated_on > old


@pytest.mark.parametrize("contact", ["EMAIL", "HOME_PHONE", "CELL_PHONE"])
def test_contact_method_round_trip(db, contact):
    """Persist and reload each supported preferred-contact enum value."""
    from DB_Models import Customer
    from DB_Models.enum_models import PreferredContactMethod
    with db.Session.begin() as session:
        customer = Customer(first_name="Alex", last_name="Rivera", phone_number="555-0100",
                            contact_method=PreferredContactMethod[contact])
        session.add(customer)
        session.flush()
        customer_id = customer.id
    with db.Session() as session:
        assert session.get(Customer, customer_id).contact_method == PreferredContactMethod[contact]
