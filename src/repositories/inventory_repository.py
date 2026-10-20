#imports
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from database.database_engine import Session
from db_models import Inventory

# Retrieves a single inventory part using its unique part or inventory ID, including its currently stored quantity.

def get_inventory_part_by_id_repo(id):
    try:
        #search by id
        with Session() as session:
            idSearch=select(Inventory).where(Inventory.id == id).order_by(Inventory.id)
            
            return session.scalars(idSearch).all()
    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can catch it)
        # The "from e" part is to keep the original error message in the traceback
        raise RuntimeError("Failed to search inventory part by ID") from e

# Retrieves inventory parts matching the provided search criteria.
def search_inventory_parts_repo(part_name):
        #so that we can throw errors
    try:
        #search by part name
        with Session() as session:
            nameSearch=select(Inventory).where(Inventory.part_name == part_name).order_by(Inventory.id)
            
            return session.scalars(nameSearch).all()
    except SQLAlchemyError as e:
        # Raise a clearer error that can be caught in the service layer (flask router can catch it)
        # The "from e" part is to keep the original error message in the traceback
        raise RuntimeError("Failed to search inventory part by name") from e

# Updates the stored quantity for an existing inventory part in the database.
# TODO: Add in error handling
def update_inventory_quantity_repo():
    pass

#get all inventory items (List_inventory)
def get_all_inventory_repo():
    try:
        #get all the types
        with Session() as session:
            inventoryList=select(Inventory).order_by(Inventory.id)
            return session.scalars(inventoryList).all()
    except SQLAlchemyError as e:
            # Raise a clearer error that can be caught in the service layer (flask router can catch it)
            # The "from e" part is to keep the original error message in the traceback
            raise RuntimeError("Failed to retrieve all inventory items") from e
