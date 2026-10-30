#from's and imports
from error_handling.error_main import AppError
from sqlalchemy.exc import MultipleResultsFound, SQLAlchemyError
from sqlalchemy import select
from database.database_engine import Session
from db_models import User, UserRole
from uuid import UUID
from collections.abc import Sequence


# Creates and stores a new user account in the database.
# TODO: Add in error handling
def add_user_repo(first_name:str, last_name:str, username:str, password:str) -> None:
    with Session() as session:
        #create user variable
        user = User(first_name=first_name, last_name=last_name, 
                    username=username, password_hash=password)
        session.add(user)            
        session.commit()


# Retrieves a user account using the user first name, last name, username or role it will return none
# TODO: Add in error handling
def search_user_repo(firstName:str|None=None, lastName:str|None=None, username:str|None=None, role:str|None=None) -> Sequence[User] | None:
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

def user_login_repo(username:str):
    with Session() as session:
        user=session.scalar(select(User).where(User.username==username))
        if user is None:
            raise ValueError("User does not exist")


# Removes or disables a user account according to the account-removal behavior implemented by the application.
def delete_user_repo(id:UUID) -> bool:
    with Session() as session:
        #Find user
        user=session.scalar(select(User).where(User.id==id))
        if user is None:
            return False
        
        #Delete user
        session.delete(user)
        session.commit()
        return True



# Stores or replaces the role assignments associated with a specific user.
def set_user_roles_repo(newRole:str, username:str) -> bool:
    with Session() as session:
        #pull up the user
        user=session.scalar(select(User).where(User.username==username))
        if user is None:
            raise ValueError("User does not exist")

        #pull up the role 
        role = session.scalar(select(UserRole).where(UserRole.role_name ==newRole))
        if role is None:
            raise ValueError("Role not found")

        #assign the role to the user
        user.roles=[role]
        session.commit()
        return True

# Add role to user returns true if the role was added otherwise returns false or an error
def add_user_role_repo(newRole:str, id:UUID) -> bool:
    with Session() as session:
        user=session.scalar(select(User).where(User.id==id))
        if user is None:
            raise ValueError("User could not be found")

        role = session.scalar(select(UserRole).where(UserRole.role_name==newRole))
        if role is None:
            raise ValueError("Role not found")

        if role in user.roles:
            return False

        user.roles.append(role)
        session.commit()
        return True

# Retrieves the roles available for assignment to users.
def list_roles_repo():
    pass

# Returns the number of users assigned to a particular role and can be used to determine whether removing an Administrator would leave the system without administrative access.
def count_users_by_role_repo():
    pass

# Takes a user id (string) as input, and returns either:
#   - A User with the selected ID
#   - None if a user isn't found in the database
# Will raise an AppError if multiple ids were found
def get_user_by_id_repo(user_id: str):
    with Session() as session:
        userIdSearch=select(User).where(User.id == user_id)

        try:
            user = session.execute(userIdSearch).scalar_one_or_none()
        except MultipleResultsFound:
            raise AppError("Duplicate user IDs in database.")

        # Returns none if the user isn't found in the database. This is required functionality by Flask-Login.
        return user
