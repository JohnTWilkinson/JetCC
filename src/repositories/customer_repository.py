from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database_engine import Session
from db_models import Customer
from error_handling.error_main import *


# Creates and stores a new customer record in the database.
def add_customer_repo(firstName: str, lastName: str, email: str, phone: str, street:str, city:str, state:str, zip:str):
    with Session() as session:
        # Create the customer record first
        customer = Customer(first_name=firstName, last_name=lastName, 
                                email=email, phone_number=phone,
                                street_address=street, city=city, state=state,zip_code=zip)
        session.add(customer)

        session.commit()

        customer_id = customer.id

        if customer != []:
            return customer_id
        else:
            raise DuplicateError ("Failed to add customer")

# Retrieves a single customer record using its unique customer ID.
def get_customer_by_email_repo(customerEmail:str):
    with Session() as session:
        customer=select(Customer).where(Customer.email == customerEmail)

        if customer is not None:
            return session.scalar(customer)
        else:
            raise ValidationError("Failed to retrieve customer by email")

# Retrieves the customer records currently stored in the database.
def list_customers_repo():
    #This should list all customers sorted by customer id
    with Session() as session:
        customerList=select(Customer).options(selectinload(Customer.equipment)).order_by(Customer.id)

        if customerList is None:
            raise WrongFieldError("Failed to list customers")
        else:
            return session.scalars(customerList).all()
    
# Retrieves customer records matching the provided search criteria.
def search_customers_repo(firstName: str|None =None, lastName: str|None = None, phoneNumber:str|None = None) -> Sequence[Customer] | None:
    with Session() as session:
        query=select(Customer).order_by(Customer.id)
        if firstName is None and lastName is None and phoneNumber is None:
            return session.scalars(query).all()
        if firstName is not None:
            query=query.where(Customer.first_name==firstName)
        if lastName is not None:
            query=query.where(Customer.last_name==lastName)
        if phoneNumber is not None:
            query=query.where(Customer.phone_number==phoneNumber)
        
        return session.scalars(query).all()

# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def deactivate_customer_repo(customerEmail) -> None:
    with Session() as session:
        # Saying that we want to delete a customer record based on the provided customer ID
        query = select(Customer).where(Customer.email == customerEmail)
        customer = session.scalar(query)
        if customer is None:
            raise WrongFieldError("Customer could not be found")
        
        customer.is_active=False
        
        session.commit()
