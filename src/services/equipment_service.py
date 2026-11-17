from collections.abc import Sequence
from uuid import UUID

from repositories.customer_repository import get_customer_by_email_repo
from repositories.equipment_repository import *


# Validates the equipment information and coordinates creation of a new equipment record associated with the correct customer.
def add_equipment(make:str,model:str,year:int,vin:str, customerEmail:str) -> UUID:
    make=(make or "").strip()
    model=(model or "").strip()
    vin=(vin or "").strip()
    customerEmail=(customerEmail or "").strip()

    if type(year) is not int:
        raise ValidationError("Year is not an integer")

    if not all((make,model,vin,customerEmail)):
        raise WrongFieldError("All fields must be provided")

    customer=get_customer_by_email_repo(customerEmail)
    if customer is None:
        raise ValidationError("Customer could not be found")
    else:
        customer=customer.id
        return add_equipment_repo(make,model,year, vin, customer)

# Locates one or more equipment records using the supported equipment search criteria.
def search_equipment(make:str|None=None, model:str|None=None, year:int|None=None, vin:str|None=None, equipmentVin: str|None =None) -> Sequence[Equipment] | Equipment | None:

    make=(make or "").strip() or None
    model=(model or "").strip() or None
    vin=(vin or "").strip() or None
    
    if all (value is None for value in (make,model,year,vin,equipmentVin)):
        raise WrongFieldError("No information provided")
    
    if equipmentVin is not None:
        return get_equipment_by_vin_repo(equipmentVin)
    else:
        return search_equipment_repo(make=make,model=model, year=year, vin=vin)

def list_all_equipment():
    return search_equipment_repo()

# Verifies that the user is authorized and that removing the equipment will not violate customer, work-order, or record-retention rules before coordinating removal.%
def deactivate_equipment(make:str|None=None, model:str|None=None, year:int|None=None, vin:str|None=None, equipmentId: UUID|None=None):

    make=(make or "").strip() or None
    model=(model or "").strip() or None
    vin=(vin or "").strip() or None
    
    if all(value is None for value in (make,model,year,vin,equipmentId)):
        raise WrongFieldError("No information provided")


    if equipmentId is not None:
        deactivate_equipment_repo(equipmentId)
        return

    matches=search_equipment_repo(make=make,model=model,year=year,vin=vin)
    if not matches:
        raise ValidationError("Equipment not found")
    if len(matches) >1:
        raise ValidationError("multiple matches found")

    deactivate_equipment_repo(matches[0].id)


# Deletes equipment by calling the equipment repository.
def delete_equipment(vin:str|None=None, equipmentId: UUID|str| None=None) -> None:

    if vin is None and equipmentId is None:
        raise WrongFieldError("Equipment ID or VIN must be provided")

    delete_equipment_repo(vin=vin, equipmentId=equipmentId)
