"""Persisted user defaults and role relationships, independent of authorization APIs."""

import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError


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
