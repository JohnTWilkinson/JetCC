#froms and imports
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from Database.database_engine import Session
from DB_Models import User
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy import Select
    from collections.abc import Sequence


# Creates and stores a new user account in the database.
# TODO: Add in error handling
def add_user_repo(first_name, last_name, username,password) -> str:
    with Session() as session:
        #create user variable
        user = User(first_name=first_name, last_name=last_name, username=username, password=password)
        session.add(user)
        session.commit()


    return f"User information (ID: {user.id}, First Name: {user.first_name}, Last Name: {user.last_name})"

# Retrieves a user account using its user name or will return none
# TODO: Add in error handling
def get_user_by_name_repo(userFirstName:str, userLastName:str) -> Sequence[User] | None:
        with Session() as session:
            userSearch: Select[tuple[User]]=select(User).where(User.last_name==userLastName, 
                                        User.first_name==userFirstName)
            return session.scalars(userSearch).all()        

# Retrieves the user account associated with the supplied login identifier so the service layer can perform authentication.
# TODO: Add in error handling
def get_user_for_login_repo(userUsername:str) ->Sequence[User] | None:
    with Session() as session:
        loginSearch: Select[tuple[User]] = select(User).where(User.username == userUsername)

        return session.scalars(loginSearch).all()
    pass

# Retrieves user accounts matching the provided search or filter criteria. With no filters, it can return the available user list.
def search_users_repo():
    pass

# Removes or disables a user account according to the account-removal behavior implemented by the application.
def delete_user_repo():
    pass

# Retrieves the roles currently assigned to a specific user.
def get_user_roles_repo():
    pass

# Stores or replaces the role assignments associated with a specific user.
def set_user_roles_repo():
    pass

# Retrieves the roles available for assignment to users.
def list_roles_repo():
    pass

# Returns the number of users assigned to a particular role and can be used to determine whether removing an Administrator would leave the system without administrative access.
def count_users_by_role_repo():
    pass
