from error_handling.error_main import WrongFieldError
from repositories.inventory_repository import *


def add_inventory(part_name:str,part_num:str,quantity:int):
    if part_name is None or part_num is None or quantity is None:
        raise WrongFieldError("Part information was not fully provided")
    else:
        return add_inventory_repo(part_name,part_num,quantity)

# Locates one or more inventory parts using supported search information such as part name or part number.
def search_inventory_parts(part_name: str):
    if part_name is None or not part_name.strip():
        raise WrongFieldError("Must provide part Name")
    else:
        return search_inventory_parts_repo(part_name)


# Lists all parts that are in TODO: when the ir.list_inventory is created do this
def list_inventory_parts():
    return get_all_inventory_repo()

# Determines whether a selected part is currently in stock and returns the quantity currently available.
def check_part_availability():
    pass

# Validates a new inventory quantity and coordinates updating the stored quantity for an existing part.%
def update_inventory_quantity():
    pass
