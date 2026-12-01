from uuid import UUID

from error_handling.error_main import WrongFieldError
from repositories.inventory_repository import *


def add_inventory(part_name:str,part_num:str,quantity:int):
    if part_name is None or part_num is None or quantity is None:
        raise WrongFieldError("Part information was not fully provided")
    else:
        return add_inventory_repo(part_name,part_num,quantity)


#Todo update to utilize new inventory search repo
# Locates one or more inventory parts using supported search information such as part name or part number.
def filter_inventory(part_name: str):
    if part_name is None or not part_name.strip():
        raise WrongFieldError("Must provide part Name")
    else:
        return filter_inventory_parts_repo(part_name)

def search_inventory(query: str):
    return search_inventory_repo(query)

# Lists all parts that are in TODO: when the ir.list_inventory is created do this
def list_inventory_parts():
    return get_all_inventory_repo()

# Determines whether a selected part is currently in stock and returns the quantity currently available.
def check_part_availability():
    pass

# Updates the stored quantity for an existing inventory part.
def update_inventory_quantity(id: UUID|str, new_quantity: int) -> Inventory:
    return update_inventory_quantity_repo(id=id, new_quantity=new_quantity)

# deletes an inventory part fully from the database.
def delete_inventory(partId: UUID|str|None=None, partNum: str|None=None) -> None:
    if partId is None and partNum is None:
        raise WrongFieldError("Part Id or Part Num must be provided")
    delete_inventory_repo(partId=partId,partNum=partNum)
