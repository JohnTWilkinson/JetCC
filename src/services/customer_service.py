from collections.abc import Sequence
from uuid import UUID

from db_models import Customer
from db_models.enum_models import PreferredContactMethod
from error_handling.error_main import DuplicateError, WrongFieldError
from repositories.customer_repository import *


# Validates customer information and coordinates the creation of a new customer record.
def add_customer(first_name:str,last_name:str, email:str, phone_number:str, street:str, city:str, state:str, zip:str):
        first_name=(first_name or "").strip()
        last_name=(last_name or "").strip()
        email=(email or "").strip()
        phone_number=(phone_number or "").strip()
        street=(street or "").strip()
        city=(city or "").strip()
        state=(state or "").strip()
        zip=(zip or "").strip()

        if not all((first_name,last_name,email,phone_number,street,city,state,zip)):
            raise WrongFieldError("All fields must be provided")
    
    #See if customer username exists
        if (get_customer_by_email_repo(email)):
            raise DuplicateError("This customer already exists")
        else:
            return add_customer_repo(first_name,last_name,email,phone_number,street,city,state,zip)

# Retrieves the customers available to the authorized user so they can be viewed or selected.
def list_customers():
    return list_customers_repo()


#TODO Need to change search customer to use new search repo function
# Locates one or more customer records using the supported customer search criteria.
def filter_customers(first_name: str|None =None, last_name: str|None = None, email: str |None = None, phone_number:str|None = None) -> Customer| Sequence[Customer] | None:
        
        #Normalize search to clear blank spaces or establish None
        first_name=(first_name or "").strip() or None
        last_name=(last_name or "").strip() or None
        email=(email or "").strip() or None
        phone_number=(phone_number or "").strip() or None

        if first_name is None and last_name is None and email is None and phone_number is None:
            raise WrongFieldError("Input Fields must be provided")
        
        if email:
            return get_customer_by_email_repo(customerEmail=email)
        else:
            return filter_customers_repo(
                firstName=first_name, 
                lastName=last_name, 
                phoneNumber=phone_number,
                )

# Coordinates updating selected customer details using the customer ID.
def update_customer(
    customerId: UUID|str, *, first_name: str|None=None, last_name: str|None=None,
    email: str|None=None, phone_number: str|None=None, other_phone_number: str|None=None,
    street: str|None=None, city: str|None=None, state: str|None=None, zip: str|None=None,
    contact_method: PreferredContactMethod|str|None=None,
) -> Customer:
    """Return the updated customer; blank optional contact fields clear them."""
    return update_customer_repo(
        customerId=customerId, first_name=first_name, last_name=last_name, email=email,
        phone_number=phone_number, other_phone_number=other_phone_number,
        street=street, city=city, state=state, zip=zip, contact_method=contact_method,
    )


# Verifies that the user is authorized and that the customer can be removed under the system's data-integrity rules before coordinating the removal
def remove_customer(customer_email:str):
    customer_email=customer_email.strip()

    if not customer_email:
        raise WrongFieldError("Email must be provided")

    return deactivate_customer_repo(customer_email)
    

# Deletes customer by calling delete customer repo
def delete_customer(customerEmail:str|None=None, customerId: UUID|str| None=None) -> None:

    if customerEmail is None and customerId is None:
        raise WrongFieldError("Customer Email or Customer Id is required")

    delete_customer_repo(customerEmail=customerEmail,customerId=customerId)


# function to retrieve customer by email
def get_customer_by_email(email:str):
    if not isinstance(email,str):
        raise WrongFieldError("Email must be a string")
    
    email=email.strip()

    if not email:
        raise WrongFieldError("Email cannot be empty")

    return get_customer_by_email_repo(customerEmail=email)

def search_customer(term: str|None=None) -> Sequence[Customer]:
    if term is not None and not isinstance(term, str):
        raise WrongFieldError("Search term must be a string")

    term = (term or "").strip() or None
    if term is None:
        raise WrongFieldError("Search term cannot be empty")
    return search_customers_repo(term=term)

