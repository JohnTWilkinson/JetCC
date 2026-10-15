from sqlalchemy import select
from database.database_engine import Session
from typing import TYPE_CHECKING
from DB_Models import Customer



# Creates and stores a new customer record in the database.
def add_customer_repo(first_name:str, last_name:str, phone_number:str):
    with Session() as session:
        
        # Create the customer record first
        customer = Customer(first_name=first_name, last_name=last_name, phone_number=phone_number)
        session.add(customer)

        session.flush()
        session.commit()

        customer_id = customer.id

    return customer_id

# Retrieves a single customer record using its unique customer ID.
def get_customer_by_id_repo():
    pass

# Retrieves the customer records currently stored in the database.
def list_customers_repo():
    #This should list all customers sorted by customer id
    with Session() as session:
        customerList=select(Customer).order_by(Customer.id)

        return session.scalars(customerList).all()

# Retrieves customer records matching the provided search criteria.
def search_customers_name_repo(first_name, last_name):
    with Session() as session:
        #change for where it search for the last name; then look for the first name that matches = same
        #if statement for quesry 1, all query 2 if quety 1 is not null. Query 2 is go9int to be first name
        customerSearch=select(Customer).where(Customer.last_name == last_name,
                                    Customer.first_name == first_name
                                    ). order_by(Customer.id)

        return session.scalars(customerSearch).all()
# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def delete_customer_repo():
    pass
