#imports
from flask import session
from sqlalchemy import Sequence, Uuid, or_, select

from database.database_engine import Session
from db_models import Inventory
from error_handling.error_main import *

from sqlalchemy.exc import IntegrityError


def add_inventory_repo(part_name:str, part_num:str,quantity:int):
    if part_name is None or part_num is None or quantity is None:
        raise WrongFieldError("Part information is needed")
    with Session() as session:
        part=Inventory(part_name=part_name,part_number=part_num,quantity=quantity)

        try:
            session.add(part)
            session.flush()
            part_id = part.id
            session.commit()

        except IntegrityError as exc:
            session.rollback()
            
            if str(exc.orig) == "UNIQUE constraint failed: part.part_number":
                            raise DuplicateError(
                                "Part Number already exists"
                            ) from exc
            
            raise
            
        return part_id



# Retrieves a single inventory part using its unique part or inventory ID, including its currently stored quantity.
def get_inventory_part_by_id_repo(id: Uuid):
    #search by id
    with Session() as session:
        idSearch=session.scalars(select(Inventory).where(Inventory.id == id).order_by(Inventory.id)).all()

        if idSearch != []:
            return idSearch
        else:
            raise ValidationError("Failed to search inventory part by ID")

# Retrieves inventory parts matching the provided search criteria.
def filter_inventory_parts_repo(part_name: str):
    if part_name is None or not part_name.strip():
        raise WrongFieldError("Part name must be provided")
    #search by part name
    with Session() as session:
        nameSearch=select(Inventory).where(Inventory.part_name == part_name).order_by(Inventory.id)

        if nameSearch != []:
            return session.scalars(nameSearch).all()
        else:
            raise WrongFieldError("Failed to search inventory part by name")

def search_inventory_parts_repo(term: str | None = None) -> Sequence[Inventory]:
    query = select(Inventory).order_by(Inventory.id)

    if term and term:
        for word in term.split():
            pattern = f"%{word}%"
            query = query.where(or_(
                Inventory.part_name.ilike(pattern),
                Inventory.part_number.ilike(pattern),
            ))
    return session.scalars(query).all()

# Updates the stored quantity for an existing inventory part in the database.
def update_inventory_quantity_repo(id: Uuid, new_quantity: int):
    part_id = select(Inventory).where(Inventory.id==id)

    #Making sure its not a negative number
    if new_quantity < 0:
        raise WrongFieldError("Quantity cannot be negative")

    with Session() as session:

        #search by id
        part = session.get(Inventory, part_id)
        if part is None:
            raise WrongFieldError(f"No inventory part with id {part_id}")

        #update the quantity
        part.quantity = new_quantity
        session.commit()

#get all inventory items (List_inventory)
def get_all_inventory_repo():
    #get all the types
    with Session() as session:
        inventoryList=select(Inventory).order_by(Inventory.id)
        if inventoryList != []:
            return session.scalars(inventoryList).all()
        else:
            raise WrongFieldError("Failed to retrieve all inventory items")
