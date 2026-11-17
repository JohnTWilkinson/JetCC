from uuid import UUID

from werkzeug.security import check_password_hash, generate_password_hash

from db_models import User
from error_handling.error_main import *
from repositories.users_repository import *


# Validates a user's login credentials, retrieves their assigned roles and permissions, and allows access when authentication is successful.
# Function calls a user and then the service checks the password hash against the password.
def login_user(username:str, password:str|None=None) -> User:
    if not username or not password:
        raise WrongFieldError("Must input username and password.")
        
    
    user=user_login_repo(username=username)

    if user is None:
        raise ValidationError("That username isn't found.")
    if check_password_hash(user.password_hash,password) is False:
        raise ValidationError("Incorrect Password.")
    if user.is_active is False:
        raise AppError("That user has been deactivated.")
    return user

# Validates new-user information, protects the user's password, creates the account, and returns the users id.
def add_user(firstName:str, lastName:str, username:str, password:str) -> UUID:
    password_hash=generate_password_hash(password)
    user=add_user_repo(firstName=firstName, lastName=lastName,username=username,password_hash=password_hash)
    return user


# Takes a user id (string) as input, and returns either:
#   - A User with the selected ID
#   - None if a user isn't found in the database
# Will raise an AppError if multiple ids were found
def get_user_by_id(user_id: UUID):
    return get_user_by_id_repo(user_id)


# Verifies that the user may be removed without causing an administrative lockout and coordinates removal or disabling of the account.
def deactivate_user(username:str):
    deactivate_user_repo(username)


# Deletes a user by calling the user repository.
def delete_user(userId: UUID|str|None=None, username: str|None=None) -> None:
    if userId is None and username is None:
        raise WrongFieldError("User ID or username must be provided")

    delete_user_repo(id=userId, username=username)

# Validates and changes the roles assigned to an existing user so their system access reflects their current responsibilities.
def update_user_roles(roleNames: list[str], username:str):
    set_user_roles_repo(roleNames=roleNames, username=username)

# Creates the first Administrator account during initial system setup after verifying that an Administrator account does not already exist.
def create_initial_administrator(username):
    numUsers=count_users_in_role_repo("Admin")
    if numUsers == 0:
        raise ValidationError("There is already an administrator")

# Retrieves users using the supported search and filter criteria. When no criteria are provided, it can also be used to return the available user list.
def search_users():
    pass

# Checks to see if the user has admin permissions
def has_permissions_admin():
    pass

# Checks to see if the user has service advisor permissions
def has_permissions_service_advisor():
    pass

# Checks to see if the user has parts permissions
def has_permissions_parts():
    pass

# Checks to see if the user has technician permissions%
def has_permissions_tech():
    pass
