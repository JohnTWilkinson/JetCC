from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from database.database_engine import Session
from db_models import Customer
from db_models.enum_models import PreferredContactMethod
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
def filter_customers_repo(firstName: str|None =None, lastName: str|None = None, phoneNumber:str|None = None) -> Sequence[Customer] | None:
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

def search_customers_repo(term: str | None = None) -> Sequence[Customer]:
    with Session() as session:
        query = select(Customer).order_by(Customer.id).options(selectinload(Customer.equipment))

        if term:
            for word in term.split():
                pattern = f"%{word}%"
                query = query.where(or_(
                    Customer.first_name.ilike(pattern),
                    Customer.last_name.ilike(pattern),
                    Customer.email.ilike(pattern),
                    Customer.phone_number.ilike(pattern),
                ))

        return session.scalars(query).all()

# Updates selected customer details and returns the saved record.
def update_customer_repo(
    customerId: UUID|str, *, first_name: str|None=None, last_name: str|None=None,
    email: str|None=None, phone_number: str|None=None, other_phone_number: str|None=None,
    street: str|None=None, city: str|None=None, state: str|None=None, zip: str|None=None,
    contact_method: PreferredContactMethod|str|None=None,
) -> Customer:
    """None leaves a field unchanged; blank contact fields clear it."""
    if isinstance(customerId, str):
        try:
            customerId = UUID(customerId.strip())
        except ValueError as exc:
            raise WrongFieldError("Customer ID must be a UUID") from exc
    elif not isinstance(customerId, UUID):
        raise WrongFieldError("Customer ID must be a UUID")

    updates = {
        "first_name": first_name, "last_name": last_name, "email": email,
        "phone_number": phone_number, "other_phone_number": other_phone_number,
        "street_address": street, "city": city, "state": state, "zip_code": zip,
        "contact_method": contact_method,
    }
    updates = {field: value for field, value in updates.items() if value is not None}
    if not updates:
        raise WrongFieldError("At least one customer field must be provided")

    for field, value in updates.items():
        if field == "contact_method":
            if isinstance(value, PreferredContactMethod):
                continue
            if not isinstance(value, str):
                raise WrongFieldError("Invalid preferred contact method")
            value = value.strip()
            try:
                updates[field] = PreferredContactMethod(value) if value else None
            except ValueError as exc:
                raise WrongFieldError("Invalid preferred contact method") from exc
        else:
            if not isinstance(value, str):
                raise WrongFieldError(f"{field.replace('_', ' ').capitalize()} must be a string")
            value = value.strip()
            if not value and field != "other_phone_number":
                raise WrongFieldError(f"{field.replace('_', ' ').capitalize()} cannot be blank")
            updates[field] = value or None

    with Session() as session:
        customer = session.get(Customer, customerId)
        if customer is None:
            raise ValidationError("No customer found with that ID")

        if "email" in updates:
            duplicate = session.scalar(select(Customer.id).where(
                Customer.email == updates["email"], Customer.id != customerId,
            ))
            if duplicate is not None:
                raise DuplicateError("Customer email already exists")

        for field, value in updates.items():
            setattr(customer, field, value)
        try:
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            if str(exc.orig) == "UNIQUE constraint failed: customers.email":
                raise DuplicateError("Customer email already exists") from exc
            raise ValidationError("Customer could not be updated") from exc

        session.refresh(customer)
        return customer


# Deactivate a customer record from the database after the service layer has determined that removal is permitted.
def deactivate_customer_repo(customerEmail) -> None:
    with Session() as session:
        # Saying that we want to delete a customer record based on the provided customer ID
        query = select(Customer).where(Customer.email == customerEmail)
        customer = session.scalar(query)
        if customer is None:
            raise WrongFieldError("Customer could not be found")
        
        customer.is_active=False
        
        session.commit()


# Delete a customer record from the database.
def delete_customer_repo(customerEmail:str|None=None, customerId: UUID|str|None=None):

    if customerEmail is not None:
        if not isinstance(customerEmail, str):
            raise WrongFieldError("Customer Email must be a String")

        customerEmail = customerEmail.strip() or None

    # Validate and normalize the ID.
    if isinstance(customerId, str):
        try:
            customerId = UUID(customerId.strip())
        except ValueError as exc:
            raise WrongFieldError("Customer ID must be a UUID") from exc
    elif customerId is not None and not isinstance(customerId, UUID):
        raise WrongFieldError("Customer ID must be a UUID")

    # Check after normalization so blank emails count as missing.
    if customerEmail is None and customerId is None:
        raise WrongFieldError(
            "Must provide either Customer ID or Customer Email"
        )

    with Session() as session:
        if customerId is not None:
            customer=session.get(Customer,customerId)
            if customer is None:
                raise ValidationError("No Customer found with that ID")
            if customerEmail is not None:
                if customer.equipment:
                    raise ValidationError("Cannot delete customer with linked Equipment, Deactivate instead")
                if customer.email != customerEmail:
                    raise ValidationError("Customer email does not match the email on customer ID Profile")
                session.delete(customer)
                session.commit()
                return
            else:
                if customer.equipment:
                    raise ValidationError("Cannot delete customer with linked Equipment, Deactivate instead")
                session.delete(customer)
                session.commit()
        else:
            query=select(Customer).where(Customer.email==customerEmail)
            customer = session.scalar(query)
            if customer is None:
                raise WrongFieldError("No Customer found with that Email")
            if customer.equipment:
                raise ValidationError("Cannot delete customer with linked Equipment, Deactivate instead")
            session.delete(customer)
            session.commit()

