#from's and imports
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from database.database_engine import Session
from db_models import User, UserRole
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy import Select
    from collections.abc import Sequence


# Creates and stores a new user account in the database.
# TODO: Add in error handling
def add_user_repo(first_name:str, last_name:str, username:str, password:str ) -> User:
    with Session() as session:
        #create user variable
        user = User(first_name=first_name, last_name=last_name, 
                    username=username, password=password)
        session.add(user)
        session.commit()

        session.refresh(user)

    return user

# Retrieves a user account using its user name or will return none
# TODO: Add in error handling
def get_user_repo(firstName:str|None=None, lastName:str|None=None, username:str|None=None, role:str|None=None) -> Sequence[User] | None:
        with Session() as session:
            query=select(User)
            if firstName and lastName and username and role is None:
                return None
            if firstName is not None:
                query=query.where(User.first_name == firstName)
            if lastName is not None:
                query=query.where(User.last_name == lastName)
            if username is not None:
                query=query.where(User.username == username)
            if role is not None:
                query=query.where(User.roles == role)

            return session.scalars(query).all()     


'''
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
'''

# Removes or disables a user account according to the account-removal behavior implemented by the application.
def delete_user_repo(firstName:str|None=None, lastName:str|None=None, username:str|None=None, role:str|None=None) -> bool:
    with Session() as session:
        #Find user
        user_delete=get_user_repo(firstName=firstName,lastName=lastName,username=username,role=role)
        
        #Delete user
        session.delete(user_delete)
        session.commit()

        # Have python check the current search
        session.refresh(user_delete)

        #if deletion successful return true 
        if user_delete is None:
            return True
        else:
            return False


'''
# Retrieves the roles currently assigned to a specific user.
def get_user_roles_repo():
    pass
'''

# Stores or replaces the role assignments associated with a specific user.
def set_user_roles_repo(newRole:str, username:User):
    with Session() as session:
        #pull up the user
        query=select(User).where(User.username==username)
        user=session.scalar(query)
        if user is None:
            raise ValueError("User does not exist")

        #pull up the role 
        role = session.scalar(select(UserRole).where(UserRole.role_name ==newRole))
        if role is None:
            raise ValueError("Role not found")

        #assign the role to the user
        user.roles=[role]
        session.commit()

# Retrieves the roles available for assignment to users.
def list_roles_repo():
    pass

# Returns the number of users assigned to a particular role and can be used to determine whether removing an Administrator would leave the system without administrative access.
def count_users_by_role_repo():
    pass
