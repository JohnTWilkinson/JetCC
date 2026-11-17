#from's and imports
from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import func, or_, select, text
from sqlalchemy.exc import MultipleResultsFound

from database.database_engine import Session
from db_models import User, UserRole
from error_handling.error_main import (
    AppError,
    DuplicateError,
    ValidationError,
    WrongFieldError,
)

_ADMINISTRATOR_ROLES = ("Admin", "Administrator")


def _lock_user_changes(session):
    """Serialize guarded user changes before reading administrator membership."""
    if session.get_bind().dialect.name == "sqlite":
        session.execute(text("BEGIN IMMEDIATE"))
    else:
        session.execute(select(User.id).order_by(User.id).with_for_update()).all()


def _require_another_active_administrator(session, user_id: UUID):
    other_administrator_id = session.scalar(
        select(User.id).where(
            User.id != user_id,
            User.is_active.is_(True),
            User.roles.any(UserRole.role_name.in_(_ADMINISTRATOR_ROLES)),
        ).limit(1)
    )
    if other_administrator_id is None:
        raise ValidationError("Cannot remove administrator access without another active administrator")


# Creates and stores a new user account in the database. Returns user ID
# TODO: Add in error handling
def add_user_repo(firstName:str, lastName:str, username:str, password_hash:str) -> UUID:
    with Session() as session:
        user = User(first_name=firstName, last_name=lastName, 
                    username=username, password_hash=password_hash)
        query= session.scalar(select(User).where(User.username==user.username))
        if query is not None:
            raise DuplicateError("User is already in the database")
        
        session.add(user)            
        session.commit()
        return user.id


# Retrieves a user account using the user first name, last name, username or role it will return none
# TODO: Add in error handling
def filter_user_repo(firstName:str|None=None, lastName:str|None=None, username:str|None=None, role:str|None=None) -> Sequence[User] | None:
        with Session() as session:
            query=select(User)
            if firstName is None and lastName is None and username is None and role is None:
                return None
            if firstName is not None:
                query=query.where(User.first_name == firstName)
            if lastName is not None:
                query=query.where(User.last_name == lastName)
            if username is not None:
                query=query.where(User.username == username)
            if role is not None:
                query=query.where(User.roles.any(UserRole.role_name == role))

            return session.scalars(query).all()

def search_user_repo(term: str | None = None) -> Sequence[User]:
    with Session() as session:
        query = select(User).order_by(User.id)

        if term and term:
            for word in term.split():
                pattern = f"%{word}%"
                query = query.where(or_(
                    User.first_name.ilike(pattern),
                    User.last_name.ilike(pattern),
                    User.username.ilike(pattern),
                ))

        return session.scalars(query).all()

# Return a list of all users
def list_all_users() -> Sequence[User]:
    with Session() as session:
        return session.scalars(select(User)).all()

def user_login_repo(username:str) -> User | None:
    with Session() as session:
        user=session.scalar(select(User).where(User.username==username))
    return user


# Deletes a user unless it has linked work orders or leaves no active administrator.
def delete_user_repo(id: UUID|str|None=None, username: str|None=None) -> bool:
    if username is not None and not isinstance(username, str):
        raise WrongFieldError("Username must be a string")

    username = (username or "").strip() or None

    if isinstance(id, str):
        try:
            id = UUID(id.strip())
        except ValueError as exc:
            raise WrongFieldError("User ID must be a UUID") from exc
    elif id is not None and not isinstance(id, UUID):
        raise WrongFieldError("User ID must be a UUID")

    if id is None and username is None:
        raise WrongFieldError("Must provide either User ID or username")

    with Session() as session:
        _lock_user_changes(session)
        if id is not None:
            user = session.get(User, id)
            if user is None:
                raise ValidationError("No user found with that ID")
            if username is not None and user.username != username:
                raise ValidationError("Username does not match the user ID")
        else:
            user = session.scalar(select(User).where(User.username == username))
            if user is None:
                raise WrongFieldError("No user found with that username")

        if user.work_orders_created:
            raise ValidationError("Cannot delete user with linked work orders, deactivate instead")

        if any(role.role_name in _ADMINISTRATOR_ROLES for role in user.roles):
            _require_another_active_administrator(session, user.id)

        session.delete(user)
        session.commit()
        return True



# Stores or replaces the role assignments associated with a specific user.
def set_user_roles_repo(roleNames:list[str], username:str):

    requested_roles=set(roleNames)
    
    with Session() as session:
        _lock_user_changes(session)
        #pull up the user
        user=session.scalar(select(User).where(User.username==username))
        if user is None:
            raise ValidationError("User does not exist")

        #pull up the role 
        roles = session.scalars(select(UserRole).where(UserRole.role_name.in_(requested_roles))).all()
        
        current_roles = {role.role_name for role in roles}
        roles_needed = requested_roles - current_roles
        
        if roles_needed:
            raise ValidationError("Role not found")

        if (
            user.is_active
            and any(role.role_name in _ADMINISTRATOR_ROLES for role in user.roles)
            and not requested_roles.intersection(_ADMINISTRATOR_ROLES)
        ):
            _require_another_active_administrator(session, user.id)

        #assign the role to the user
        user.roles= list(roles)
        session.commit()

# Add role to user returns true if the role was added otherwise returns false or an error
def add_user_role_repo(newRole:str, id:UUID) -> bool:
    with Session() as session:
        user=session.scalar(select(User).where(User.id==id))
        if user is None:
            raise ValidationError("User could not be found")

        role = session.scalar(select(UserRole).where(UserRole.role_name==newRole))
        if role is None:
            raise ValidationError("Role doesn't exist")

        if role in user.roles:
            return False

        user.roles.append(role)
        session.commit()
        return True

# Retrieves the roles available for assignment to users.
def list_user_roles_repo(username:str) -> Sequence[UserRole] | None:
    with Session() as session:
        user=session.scalar(select(User).where(User.username==username))
        if user is None:
            return None #Replace with error handling
        else:
            return user.roles

# Returns the number of users assigned to a particular role.
def count_users_in_role_repo(role:str) -> int | None:
    with Session() as session:
        num_users =session.scalar(select(func.count(User.id)).select(User).where(User.roles==role))
        if not num_users:
            return None # TODO add in error handling here
        else:
            return num_users

# Takes a user id (string) as input, and returns either:
#   - A User with the selected ID
#   - None if a user isn't found in the database
# Will raise an AppError if multiple ids were found
def get_user_by_id_repo(user_id: UUID):
    with Session() as session:
        user=select(User).where(User.id == user_id)

        try:
            user = session.execute(user).scalar_one_or_none()
        except MultipleResultsFound:
            raise AppError("Duplicate user IDs in database.")

        # Returns none if the user isn't found in the database. This is required functionality by Flask-Login.
        return user

def deactivate_user_repo(username: str) -> None:
    with Session() as session:
        _lock_user_changes(session)
        user= session.scalar(select(User).where(User.username==username))

        if user is None:
            raise ValidationError("User does not exist")

        if user.is_active and any(role.role_name in _ADMINISTRATOR_ROLES for role in user.roles):
            _require_another_active_administrator(session, user.id)

        user.is_active=False
        session.commit()
