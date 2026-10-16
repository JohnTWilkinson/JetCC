#imports
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from Database.database_engine import Session
from DB_Models import Inventory

# Retrieves a single inventory part using its unique part or inventory ID, including its currently stored quantity.
# TODO: Add in error handling
def get_inventory_part_by_id_repo(id):
    #search by id
    with Session() as session:
        idSearch=select(Inventory).where(Inventory.id == id).order_by(Inventory.id)

        return session.scalars(idSearch).all()

# Retrieves inventory parts matching the provided search criteria.
# TODO: Add in error handling
def search_inventory_parts_repo(part_name):
    #search by part name
    with Session() as session:
        nameSearch=select(Inventory).where(Inventory.part_name == part_name).order_by(Inventory.id)

        return session.scalars(nameSearch).all()
    pass

# Updates the stored quantity for an existing inventory part in the database.
# TODO: Add in error handling
def update_inventory_quantity_repo():
    pass

#get all inventory items (List_inventory)
# TODO: Add in error handling
def get_all_inventory_repo():
    #get all the types
    with Session() as session:
        inventoryList=select(Inventory).order_by(Inventory.id)

        return session.scalars(inventoryList).all()
