from error_handling.error_main import ValidationError, WrongFieldError
from repositories.equipment_repository import (
    get_equipment_by_vin_repo,
    search_equipment_repo,
)
from repositories.work_order_repository import *


# create a new work order
def create_work_order(customer_complaint:str, vin:str):
    if customer_complaint is None or vin is None:
        raise WrongFieldError("Customer Complaint or Vin is empty")
    matches=search_equipment_repo(vin=vin)
    
    if not matches:
        raise ValidationError("Equipment could not be found with that VIN")
    if len(matches)>1:
        raise ValidationError("Multiple equipment items found")
    else:
        equipment_id=matches[0].id
        return add_work_order_repo(customer_complaint,equipment_id)


# get a specific work order if they have the equipment information
def get_work_order_by_equipment(make:str|None=None,model:str|None=None,year:int|None=None, vin:str|None=None):
    make=(make or "").strip() or None
    model=(model or "").strip() or None
    vin=(vin or "").strip() or None

    if all(value is None for value in(make,model,year,vin)):
        raise WrongFieldError("Not all equipment information was provided")
    if vin is not None:
        equipment=get_equipment_by_vin_repo(vin)
        if equipment is None:
            raise ValidationError("equipment could not be found with that VIN")
        else:
            return equipment
    else:
        equipment=search_equipment_repo(make=make,model=model,year=year)
        if equipment is None:
            raise ValidationError("equipment could not be found with the provided Make, Model and Year")
        else:
            return equipment



# used when all the information isn't available and provides a search function to be able to search by equipment serial, or customer name.
def search_work_orders():
    pass

# update the information of the work_order. Used for everything except the status and the close out the work order
def update_work_order_details():
    pass

# change the work_order status
def change_work_order_status():
    pass

# check work_order against completion validation and then close out work order
def complete_work_order():
    pass
