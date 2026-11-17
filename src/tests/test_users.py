"""Persisted user defaults and role relationships, independent of authorization APIs."""

import importlib

import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from error_handling.error_main import ValidationError, WrongFieldError


def test_user_active_default_and_multiple_roles_round_trip(db):
    """Reload a user and verify active defaults plus both sides of role membership."""
    from db_models import User, UserRole

    with db.Session.begin() as session:
        user = User(
            first_name="Alex", last_name="Advisor", username="alex", password_hash="hash",
            roles=[UserRole(role_name="Administrator"), UserRole(role_name="Parts")],
        )
        session.add(user)
        session.flush()
        user_id = user.id
    with db.Session() as session:
        user = session.get(User, user_id)
        assert user.is_active is True
        assert user.date_inactive_at is None
        assert {role.role_name for role in user.roles} == {"Administrator", "Parts"}
        assert all(user in role.users for role in user.roles)


def test_role_replacement_persists(db):
    """Replace Parts with Technician and verify that only the new membership remains."""
    from db_models import User, UserRole

    with db.Session.begin() as session:
        user = User(
            first_name="Alex", last_name="Advisor", username="alex", password_hash="hash",
            roles=[UserRole(role_name="Parts")],
        )
        session.add(user)
        session.flush()
        user_id = user.id
    with db.Session.begin() as session:
        session.get(User, user_id).roles = [UserRole(role_name="Technician")]
    with db.Session() as session:
        assert [role.role_name for role in session.get(User, user_id).roles] == ["Technician"]


def test_duplicate_user_role_association_rejected(db):
    """Reject insertion of the same user/role association more than once."""
    from db_models import User, UserRole
    from db_models.junction_table_models import role_user_table

    with db.Session.begin() as session:
        role = UserRole(role_name="Administrator")
        user = User(first_name="Alex", last_name="Advisor", username="alex", password_hash="hash", roles=[role])
        session.add(user)
        session.flush()
        user_id, role_id = user.id, role.id
    with db.Session() as session:
        with pytest.raises(IntegrityError):
            session.execute(insert(role_user_table).values(user_id=user_id, role_id=role_id))
            session.commit()
        session.rollback()


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("identifier", ["id", "uuid_string", "username", "both"])
def test_delete_user_removes_membership_and_preserves_role(db, load_repository, identifier, layer):
    from db_models import User, UserRole
    from db_models.junction_table_models import role_user_table
    from sqlalchemy import select

    repository = load_repository("users")
    service = importlib.import_module("services.users_service")
    with db.Session.begin() as session:
        role = UserRole(role_name="Parts")
        target = User(first_name="Alex", last_name="Advisor", username="alex",
                      password_hash="hash", roles=[role])
        other = User(first_name="Sam", last_name="Tech", username="sam",
                     password_hash="hash", roles=[role])
        session.add_all([target, other])
        session.flush()
        target_id, other_id, role_id = target.id, other.id, role.id

    id_field = "id" if layer == "repository" else "userId"
    criteria = {
        "id": {id_field: target_id},
        "uuid_string": {id_field: f" {target_id} "},
        "username": {"username": " alex "},
        "both": {id_field: target_id, "username": " alex "},
    }[identifier]
    delete = repository.delete_user_repo if layer == "repository" else service.delete_user
    assert delete(**criteria) is (True if layer == "repository" else None)

    expected_error = ValidationError if id_field in criteria else WrongFieldError
    with pytest.raises(expected_error):
        delete(**criteria)

    with db.Session() as session:
        assert session.get(User, target_id) is None
        assert [role.id for role in session.get(User, other_id).roles] == [role_id]
        assert session.get(UserRole, role_id) is not None
        assert session.execute(select(role_user_table)).all() == [(other_id, role_id)]


@pytest.mark.parametrize("layer", ["repository", "service"])
def test_delete_user_rejects_mismatched_identifiers(db, load_repository, layer):
    from db_models import User

    repository = load_repository("users")
    service = importlib.import_module("services.users_service")
    with db.Session.begin() as session:
        first = User(first_name="Alex", last_name="Advisor", username="alex", password_hash="hash")
        second = User(first_name="Sam", last_name="Tech", username="sam", password_hash="hash")
        session.add_all([first, second])
        session.flush()
        first_id, second_id = first.id, second.id

    delete = repository.delete_user_repo if layer == "repository" else service.delete_user
    id_field = "id" if layer == "repository" else "userId"
    with pytest.raises(ValidationError):
        delete(**{id_field: first_id, "username": "sam"})

    with db.Session() as session:
        assert session.get(User, first_id) is not None
        assert session.get(User, second_id) is not None


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("role_name", ["Admin", "Administrator"])
@pytest.mark.parametrize("identifier", ["id", "username", "both"])
def test_delete_user_rejects_last_administrator(db, load_repository, role_name, identifier, layer):
    from db_models import User, UserRole

    repository = load_repository("users")
    service = importlib.import_module("services.users_service")
    with db.Session.begin() as session:
        administrator = User(first_name="Alex", last_name="Admin", username="admin",
                             password_hash="hash", roles=[UserRole(role_name=role_name)])
        session.add(administrator)
        session.flush()
        administrator_id = administrator.id

    id_field = "id" if layer == "repository" else "userId"
    criteria = {
        "id": {id_field: administrator_id},
        "username": {"username": "admin"},
        "both": {id_field: administrator_id, "username": "admin"},
    }[identifier]
    delete = repository.delete_user_repo if layer == "repository" else service.delete_user
    with pytest.raises(ValidationError, match="another active administrator"):
        delete(**criteria)

    with db.Session() as session:
        administrator = session.get(User, administrator_id)
        assert administrator.is_active is True
        assert [role.role_name for role in administrator.roles] == [role_name]


@pytest.mark.parametrize("layer", ["repository", "service"])
@pytest.mark.parametrize("target_role,other_role", [
    ("Admin", "Admin"), ("Admin", "Administrator"),
    ("Administrator", "Admin"), ("Administrator", "Administrator"),
])
@pytest.mark.parametrize("other_active", [False, True])
def test_delete_administrator_requires_another_active_administrator(db, load_repository, target_role, other_role, other_active, layer):
    from db_models import User, UserRole

    repository = load_repository("users")
    service = importlib.import_module("services.users_service")
    with db.Session.begin() as session:
        roles = {name: UserRole(role_name=name) for name in {target_role, other_role}}
        target = User(first_name="Alex", last_name="Admin", username="target",
                      password_hash="hash", roles=[roles[target_role]])
        other = User(first_name="Sam", last_name="Admin", username="other",
                     password_hash="hash", is_active=other_active, roles=[roles[other_role]])
        session.add_all([target, other])
        session.flush()
        target_id, other_id = target.id, other.id

    delete = repository.delete_user_repo if layer == "repository" else service.delete_user
    id_field = "id" if layer == "repository" else "userId"
    if other_active:
        assert delete(**{id_field: target_id}) is (True if layer == "repository" else None)
    else:
        with pytest.raises(ValidationError, match="another active administrator"):
            delete(**{id_field: target_id})

    with db.Session() as session:
        assert (session.get(User, target_id) is None) == other_active
        other = session.get(User, other_id)
        assert other.is_active == other_active
        assert [role.role_name for role in other.roles] == [other_role]
