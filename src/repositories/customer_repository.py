from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from Database.database_engine import Session
from DB_Models import Customer



# Creates and stores a new customer record in the database.
def add_customer_repo(first_name, last_name, email, phone):
    try:
        with Session() as session:
            # Create the customer record first
            customer = Customer(first_name=first_name, last_name=last_name)
            session.add(customer)
    
            # Generate the customer ID before adding related records
            session.flush()
            customer_id = customer.id

            # Save the customer's email with the same customer ID
            session.add(Customer(email_address=email, customer_id=customer_id))

            # Save the customer's phone with the same customer ID
            session.add(Customer(phone_number=phone, customer_id=customer_id))

            session.commit()
        return customer_id
    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can catch it)
        # The "from e" part is to keep the original error message in the traceback
        raise RuntimeError("Failed to add customer") from e

# Retrieves a single customer record using its unique customer ID.
def get_customer_by_id_repo(customer_id):
    try:
        with Session() as session:
        #TODO: Implement the logic to retrieve a customer record by its unique customer ID.
        customerIdSearch=select(Customer).where(Customer.id == customer_id)
        
        return session.scalars(customerIdSearch).first()
    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can catch it)
        # The "from e" part is to keep the original error message in the traceback
        raise RuntimeError("Failed to retrieve customer by ID") from e
    pass

# Retrieves the customer records currently stored in the database.
def list_customers_repo():
    #so that we can throw errors
    try:
        #This should list all customers sorted by customer id
        with Session() as session:
            customerList=select(Customer).order_by(Customer.id)
            
            return session.scalars(customerList).all()
    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can catch it)
        # The "from e" part is to keep the original error message in the traceback
        raise RuntimeError("Failed to list customers") from e
    
# Retrieves customer records matching the provided search criteria.
def search_customers_name_repo(first_name, last_name):
    #So that we can throw errors (Ask Chris to explain everything)
    try:
        with Session() as session:
            #change for where it search for the last name; then look for the first name that matches = same
            # #if statement for quesry 1, all query 2 if quety 1 is not null. Query 2 is go9int to be first name
            customerSearch=select(Customer).where(Customer.last_name == last_name,
                                    Customer.first_name == first_name
                                    ). order_by(Customer.id)
            
            return session.scalars(customerSearch).all()
    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can catch it)
        # The "from e" part is to keep the original error message in the traceback
        raise RuntimeError("Failed to search for customer") from e

    
# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def delete_customer_repo(customer_id):
    try:
        #TODO: Implement the logic to delete a customer record from the database.
        with Session() as session:
            # Saying that we want to delete a customer record based on the provided customer ID
            CustomerToDelete = session.get(Customer, customer_id)
            if CustomerToDelete is None:
                return False
            session.delete(CustomerToDelete)
            session.commit()
        return True

    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can
        raise RuntimeError("Failed to delete customer") from e
