"""Backend fixtures: real SQLite databases, repositories, and related model data."""

import importlib
import importlib.util
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def isolated_environment(tmp_path, monkeypatch):
    """Give every test its own working directory, database URL, and src import path."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(SRC))
    monkeypatch.setenv("DATABASE_URL", "sqlite:///" + (tmp_path / "shop.db").as_posix())


@pytest.fixture
def database_module():
    """Load the actual engine configuration afresh and dispose it after each test.

    A new module prevents a cached engine from retaining a previous test's URL.
    Its real SQLite connection listener is exercised by database tests.
    """
    path = SRC / "Database" / "database_engine.py"
    spec = importlib.util.spec_from_file_location("isolated_database_engine", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load the database engine module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        yield module
    finally:
        module.engine.dispose()


@pytest.fixture
def db(database_module):
    """Register every ORM model and initialize the schema in this test's database."""
    import DB_Models  # noqa: F401 -- model imports populate the shared metadata.

    database_module.init_db()
    return database_module


@pytest.fixture
def load_repository(db, monkeypatch):
    """Return a loader that gives actual repositories the isolated session factory.

    Only Session is replaced. Model imports, queries, commits, and return values
    remain the application's own implementation and can fail normally.
    """
    def load(name):
        """Import one repository and bind its existing Session to the test database."""
        module = importlib.import_module(f"repositories.{name}_repository")
        monkeypatch.setattr(module, "Session", db.Session)
        return module

    return load


@pytest.fixture
def equipment_factory():
    """Return a factory for valid equipment with an owner, brand, and type."""
    from DB_Models import Brand, Customer, Equipment, EquipmentType

    def create(session, suffix="one"):
        """Flush equipment and its dependencies without committing the caller's session."""
        equipment_type = EquipmentType(equipment_type="Vehicle", equipment_sub_type="Car")
        brand = Brand(name=f"Test brand {suffix}", equipment_types=[equipment_type])
        customer = Customer(first_name="Alex", last_name=suffix, phone_number="555-0100")
        equipment = Equipment(
            model="Test model", customer=customer, brand=brand,
            equipment_type=equipment_type, serial_number=f"SN-{suffix}",
        )
        session.add(equipment)
        session.flush()
        return equipment

    return create
