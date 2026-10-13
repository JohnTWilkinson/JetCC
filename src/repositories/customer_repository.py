from sqlalchemy import select
from Database.database_engine import Session
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from DB_Models import Customer



# Creates and stores a new customer record in the database.
def add_customer(first_name, last_name, email, phone):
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

# Retrieves a single customer record using its unique customer ID.
def get_customer_by_id():
    pass

# Retrieves the customer records currently stored in the database.
def list_customers():
    #This should list all customers sorted by customer id
    pass

# Retrieves customer records matching the provided search criteria.
def search_customers_name(first_name, last_name):
    with Session() as session:
        #change for where it search for the last name; then look for the first name that matches = same
        #if statement for quesry 1, all query 2 if quety 1 is not null. Query 2 is go9int to be first name
        customerSearch=select(Customer).where(Customer.last_name == last_name,
                                    Customer.first_name == first_name
                                    ). order_by(Customer.id)
        #query = (customerSearch
                #.outerjoin(AccountContact, AccountContact.customer_id == NameContact.id)
                #.outerjoin(PhoneContact, PhoneContact.customer_id == NameContact.id)
                #.where(or_(NameContact.full_name.ilike(like),
                            #AccountContact.email_address.ilike(like),
                            #PhoneContact.phone_number.ilike(like)))
                #.distinct())

        return session.scalars(customerSearch).all()
# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def delete_customer():
    pass
