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

# Searches equipment by make, model, or VIN using an optional search term.
def search_equipment(term: str|None=None) -> Sequence[Equipment]:
    if term is not None and not isinstance(term, str):
        raise WrongFieldError("Search term must be a string")

    term = (term or "").strip() or None
    return search_equipment_repo(term=term)


def filter_equipment(make:str|None=None,model:str|None=None,year:int|None=None,vin:str|None=None):
    for value in (make,model,vin):
        if value is not None and not isinstance(value,str):
            raise WrongFieldError("Either Make, Model or VIN is not a String")

    make=(make or "").strip() or None
    model=(model or "").strip() or None
    vin=(vin or "").strip() or None

    if all(value is None for value in(make,model,year,vin)):
        raise WrongFieldError("At least one field must be provided")

    if year is not None and type(year) is not int:
        raise WrongFieldError("Year needs to be an integer")

    return filter_equipment_repo(make=make,model=model,year=year,vin=vin)


def list_all_equipment():
    return search_equipment_repo()

# Coordinates updating equipment details and optionally assigning a different customer.
def update_equipment(
    equipmentId: UUID|str, *, make: str|None=None, model: str|None=None,
    year: int|None=None, vin: str|None=None, customerEmail: str|None=None,
) -> Equipment:
    customer_id = None
    if customerEmail is not None:
        if not isinstance(customerEmail, str):
            raise WrongFieldError("Customer email must be a string")
        customerEmail = customerEmail.strip()
        if not customerEmail:
            raise WrongFieldError("Customer email cannot be blank")
        customer = get_customer_by_email_repo(customerEmail)
        if customer is None:
            raise ValidationError("Customer could not be found")
        customer_id = customer.id

    return update_equipment_repo(
        equipmentId=equipmentId, make=make, model=model, year=year, vin=vin,
        customer_id=customer_id,
    )


# Deactivates equipment by ID or a search term matching exactly one record.
def deactivate_equipment(term: str|None=None, equipmentId: UUID|None=None) -> None:
    if term is not None and not isinstance(term, str):
        raise WrongFieldError("Search term must be a string")

    term = (term or "").strip() or None
    if term is None and equipmentId is None:
        raise WrongFieldError("Search term or equipment ID must be provided")

    if equipmentId is not None:
        deactivate_equipment_repo(id=equipmentId)
        return

    matches = search_equipment_repo(term=term)
    if not matches:
        raise ValidationError("Equipment not found")
    if len(matches) > 1:
        raise ValidationError("Multiple equipment matches found")

    deactivate_equipment_repo(id=matches[0].id)


# Deletes equipment by calling the equipment repository.
def delete_equipment(vin:str|None=None, equipmentId: UUID|str| None=None) -> None:

    if vin is None and equipmentId is None:
        raise WrongFieldError("Equipment ID or VIN must be provided")

    delete_equipment_repo(vin=vin, equipmentId=equipmentId)


#function to get equipment by its VIN
def get_equipment_by_vin(vin:str):
    if not isinstance(vin,str):
        raise WrongFieldError("VIN must be a string")
    
    vin=vin.strip()

    if not vin:
        raise WrongFieldError("VIN cannot be empty")

    return get_equipment_by_vin_repo(vin=vin)