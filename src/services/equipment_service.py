from repositories.customer_repository import get_customer_by_email_repo
from repositories.equipment_repository import *


# Validates the equipment information and coordinates creation of a new equipment record associated with the correct customer.
def add_equipment(brand:str,model:str,year:str,vin:str, customerEmail:str):
    customer=get_customer_by_email_repo(customerEmail)

    if customer is not None:
        customer=customer.id
        add_equipment_repo(brand,model,year, vin, customer)

# Locates one or more equipment records using the supported equipment search criteria.
def search_equipment():
    pass

# Verifies that the user is authorized and that removing the equipment will not violate customer, work-order, or record-retention rules before coordinating removal.%
def remove_equipment():
    pass
