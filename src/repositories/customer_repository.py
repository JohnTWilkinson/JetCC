from sqlalchemy import select

# Creates and stores a new customer record in the database.
def add_customer(name, email, phone):
    with Session(engine) as session:
        
        # Create the customer record first
        customer = NameContact(full_name=name)
        session.add(customer)

        # Generate the customer ID before adding related records
        session.flush()
        customer_id = customer.id

        # Save the customer's email with the same customer ID
        session.add(AccountContact(email_address=email, customer_id=customer_id))

        # Save the customer's phone with the same customer ID
        session.add(PhoneContact(phone_number=phone, customer_id=customer_id))

        session.commit()
        return customer_id
        
# Retrieves a single customer record using its unique customer ID.
def get_customer_by_id():
    pass

# Retrieves the customer records currently stored in the database.
def list_customers():
    
    #Use the same system as search_customer just dont but any value in
    return search_customers()

# Retrieves customer records matching the provided search criteria.
def search_customers_name(frist_name, last_name):
    with Session(engine) as session:
        customerSearch = select(NameContact).order_by(NameContact.id)

        if term:
            like = f"%{term}%"
            
            #change for where it search for the last name; then look for the first name that matches = same
            #if statement for quesry 1, all query 2 if quety 1 is not null. Query 2 is go9int to be first name
            stmt = select(customer).where(customer.last_name == last_name,
                                         customer.first_name == first_name)
            query = (customerSearch
                     .outerjoin(AccountContact, AccountContact.customer_id == NameContact.id)
                     .outerjoin(PhoneContact, PhoneContact.customer_id == NameContact.id)
                     .where(or_(NameContact.full_name.ilike(like),
                                AccountContact.email_address.ilike(like),
                                PhoneContact.phone_number.ilike(like)))
                     .distinct())

        customers = session.scalars(customerSearch).all()
        return [_customer_to_dict(session, c) for c in customers]

# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def delete_customer():
    pass
