# Creates and stores a new customer record in the database.
def add_customer(name, email, phone):
    with Session(engine) as session:
        # Create the customer record first
        customer = NameContact(full_name=name)
        session.add(customer)

        # Generate the customer ID before adding related records
        session.flush()

        # Save the customer's email with the same customer ID
        email_contact = AccountContact(
            email_address=email,
            customer_id=customer.id)
        session.add(email_contact)

        # Save the customer's phone with the same customer ID
        phone_contact = PhoneContact(
            phone_number=phone,
            customer_id=customer.id)
        session.add(phone_contact)

# Retrieves a single customer record using its unique customer ID.
def get_customer_by_id():
    pass

# Retrieves the customer records currently stored in the database.
def list_customers():
    pass

# Retrieves customer records matching the provided search criteria.
def search_customers():
    pass

# Deletes a customer record from the database after the service layer has determined that removal is permitted.
def delete_customer():
    pass
