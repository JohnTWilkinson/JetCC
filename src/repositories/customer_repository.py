from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.database_engine import Session
from db_models import Customer
from error_handling.error_main import *


# Creates and stores a new customer record in the database.
def add_customer_repo(first_name: str, last_name: str, email: str, phone: str, street:str, city:str, state:str, zip:str):
    with Session() as session:
        # Create the customer record first
        customer = Customer(first_name=first_name, last_name=last_name, 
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
def get_customer_by_id_repo(customer_id):
    with Session() as session:
        customerIdSearch=select(Customer).where(Customer.id == customer_id)

        if customerIdSearch != []:
            return session.scalars(customerIdSearch).first()
        else:
            raise ValidationError("Failed to retrieve customer by ID")

# Retrieves the customer records currently stored in the database.
def list_customers_repo():
    #This should list all customers sorted by customer id
    with Session() as session:
        customerList=select(Customer).options(selectinload(Customer.equipment)).order_by(Customer.id)

        if customerList != []:
            return session.scalars(customerList).all()
        else:
            raise WrongFieldError("Failed to list customers")
    
# Retrieves customer records matching the provided search criteria.
def search_customers_repo(email: str) -> Customer | None:
    with Session() as session:
        #change for where it search for the last name; then look for the first name that matches = same
        #if statement for query 1, all query 2 if query 1 is not null. Query 2 is going to be first name
        customerSearch=select(Customer).where(Customer.email == email)

        if customerSearch != []:
            return session.scalar(customerSearch)
        else:
            raise WrongFieldError("Failed to search for customer")

# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def delete_customer_repo(customer_id):
    with Session() as session:
        # Saying that we want to delete a customer record based on the provided customer ID
        CustomerToDelete = session.get(Customer, customer_id)
        if CustomerToDelete is None:
            return False
        session.delete(CustomerToDelete)
        session.commit()
        return True
