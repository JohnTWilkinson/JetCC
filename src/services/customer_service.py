import repositories.customer_repository as cr


# Validates customer information and coordinates the creation of a new customer record.
def add_customer(first_name:str,last_name:str, email:str, phone_number:str):
    return print("Customer ID IS: ",cr.add_customer_repo(first_name,last_name,email,phone_number))

# Retrieves the customers available to the authorized user so they can be viewed or selected.
def list_customers():
    return cr.list_customers_repo()

# Locates one or more customer records using the supported customer search criteria.
def search_customers(first_name: str, last_name: str):
    if first_name == "" or last_name == "":
        raise ValueError("First or last name must be provided")
    else:
        return print("Customer Information is: ",cr.search_customers_name_repo(first_name , last_name))

# Verifies that the user is authorized and that the customer can be removed under the system's data-integrity rules before coordinating the removal
def remove_customer():
    pass