# Creates and stores a new user account in the database.
def add_user():
    pass

# Retrieves a single user account using its unique user ID.
def get_user_by_id():
    pass

# Retrieves the user account associated with the supplied login identifier so the service layer can perform authentication.
def get_user_for_login():
    pass

# Retrieves user accounts matching the provided search or filter criteria. With no filters, it can return the available user list.
def search_users():
    pass

# Removes or disables a user account according to the account-removal behavior implemented by the application.
def delete_user():
    pass

# Retrieves the roles currently assigned to a specific user.
def get_user_roles():
    pass

# Stores or replaces the role assignments associated with a specific user.
def set_user_roles():
    pass

# Retrieves the roles available for assignment to users.
def list_roles():
    pass

# Returns the number of users assigned to a particular role and can be used to determine whether removing an Administrator would leave the system without administrative access.
def count_users_by_role():
    pass
