#imports
from sqlalchemy import select
from Database.database_engine import Session
from DB_Models import inventory

# Retrieves a single inventory part using its unique part or inventory ID, including its currently stored quantity.
def get_inventory_part_by_id(id):
    #search by id
    with Session() as session:
        idSearch=select(inventory).where(inventory.id == id).order_by(inventory.id)

        return session.scalars(idSearch).all()

# Retrieves inventory parts matching the provided search criteria.
def search_inventory_parts(part_name):
    #search by part name
    with Session() as session:
        nameSearch=select(inventory).where(inventory.part_name == part_name).order_by(inventory.id)

        return session.scalars(nameSearch).all()
    pass

# Updates the stored quantity for an existing inventory part in the database.
def update_inventory_quantity():
    pass

#get all inventory items (List_inventory)
def get_all_inventory():
    #get all the types
    with Session() as session:
        inventoryList=select(inventory).order_by(inventory.id)

        return session.scalars(inventoryList).all()
