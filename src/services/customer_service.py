from error_handling.error_main import *
from repositories.customer_repository import *


# Validates customer information and coordinates the creation of a new customer record.
def add_customer(first_name:str,last_name:str, email:str, phone_number:str, street:str, city:str, state:str, zip:str):
    #See if customer username exists
    if (search_customers_repo(email) is None):
        return add_customer_repo(first_name,last_name,email,phone_number,street,city,state,zip)
    else:
        raise DuplicateError("This customer already exists")

# Retrieves the customers available to the authorized user so they can be viewed or selected.
def list_customers():
    return list_customers_repo()

# Locates one or more customer records using the supported customer search criteria.
def search_customers(first_name: str|None =None, last_name: str|None = None, email:str|None = None, phone_number:str|None = None):
    if first_name == "" and last_name == "" and email == "" and phone_number == "":
        raise WrongFieldError("Field must be provided")
    else:
        return search_customers_repo(email)

# Verifies that the user is authorized and that the customer can be removed under the system's data-integrity rules before coordinating the removal
def remove_customer(customer_id:str):
    if(get_customer_by_id_repo(customer_id) is None):
        raise WrongFieldError("This customer does not exist")
    else:
        
        return delete_customer_repo(customer_id)
    

def get_customer_by_id(customer_id:str):
    return get_customer_by_id_repo(customer_id)
