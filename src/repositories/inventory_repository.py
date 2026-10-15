#imports
from sqlalchemy import select
from Database.database_engine import Session
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from DB_Models import Inventory

# Retrieves a single inventory part using its unique part or inventory ID, including its currently stored quantity.
def get_inventory_part_by_id():
    #search by id
    pass

# Retrieves inventory parts matching the provided search criteria.
def search_inventory_parts():
    #search by part name
    pass

# Updates the stored quantity for an existing inventory part in the database.
def update_inventory_quantity():
    pass

#get all inventory items (List_inventory)
def get_all_inventory():
    #get all the types
    with Session() as session:
        inventoryList=select(Inventory).order_by(Inventory.id)

        return session.scalars(inventoryList).all()
