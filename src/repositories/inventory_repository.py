#imports
from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from database.database_engine import Session
from db_models import Inventory
from error_handling.error_main import *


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
def get_inventory_part_by_id_repo(id: UUID):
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

def search_inventory_repo(term: str | None = None) -> Sequence[Inventory]:
    with Session() as session:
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
def update_inventory_quantity_repo(id: UUID|str, new_quantity: int) -> Inventory:
    if isinstance(id, str):
        try:
            id = UUID(id.strip())
        except ValueError as exc:
            raise WrongFieldError("Part ID must be a UUID") from exc
    elif not isinstance(id, UUID):
        raise WrongFieldError("Part ID must be a UUID")

    if type(new_quantity) is not int:
        raise WrongFieldError("Quantity must be an integer")
    if new_quantity < 0:
        raise WrongFieldError("Quantity cannot be negative")

    with Session() as session:
        part = session.get(Inventory, id)
        if part is None:
            raise WrongFieldError(f"No inventory part with id {id}")

        part.quantity = new_quantity
        session.commit()
        session.refresh(part)
        return part

#get all inventory items (List_inventory)
def get_all_inventory_repo():
    #get all the types
    with Session() as session:
        inventoryList=select(Inventory).order_by(Inventory.id)
        if inventoryList != []:
            return session.scalars(inventoryList).all()
        else:
            raise WrongFieldError("Failed to retrieve all inventory items")


# Deletes an inventory part by its ID or unique part number.
def delete_inventory_repo(partId: UUID|str|None=None, partNum: str|None=None) -> None:

    if partNum is not None and not isinstance(partNum,str):
        raise WrongFieldError("Part number must be a string")
    
    partNum = (partNum or "").strip() or None

    # Validate and normalize the ID.
    if isinstance(partId, str):
        try:
            partId = UUID(partId.strip())
        except ValueError as exc:
            raise WrongFieldError("Part ID must be a UUID") from exc
    elif partId is not None and not isinstance(partId, UUID):
        raise WrongFieldError("Part ID must be a UUID")

    # Check after normalization so blank part numbers count as missing.
    if partNum is None and partId is None:
        raise WrongFieldError("Must provide either Part ID or Part number")

    with Session() as session:
        if partId is not None:
            part = session.get(Inventory, partId)
            if part is None:
                raise ValidationError("No part found with that ID")
            if partNum is not None and part.part_number != partNum:
                raise ValidationError("Part number does not match the part ID")
        else:
            query=select(Inventory).where(Inventory.part_number==partNum)
            part = session.scalar(query)
            if part is None:
                raise WrongFieldError("No part found with that number")

        session.delete(part)
        session.commit()
