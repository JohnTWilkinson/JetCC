#imports and from
from sqlalchemy import Uuid
from database.database_engine import Session, select
from db_models import Equipment
from error_handling.error_main import *


# Creates and stores a new equipment record in the database with its customer relationship.
def add_equipment_repo(customer_id:Uuid):
    #addEquipment
    with Session() as session:
        # Add the equipment to the database
        addEquipment = Equipment(customer_id=customer_id)

        session.add(addEquipment)

        session.flush()
        session.commit()
            
        addEquipment_id = addEquipment.id

        if addEquipment != []:
            return addEquipment_id
        else:
            raise DuplicateError("Failed to add equipment")

# Retrieves a single equipment record using its unique equipment ID, including the information needed to review its relationships.
def get_equipment_by_id_repo(id:Uuid):
        #search by id
    with Session() as session:
        getEquipment = session.get(Equipment, id)

        if getEquipment is None:
            raise WrongFieldError("Equipment doesn't exist")
        
        getEquipment.work_orders
        return getEquipment

# Retrieves equipment records matching the provided search criteria.
def search_equipment_repo(model:str|None=None, year:str|None=None, vin:str|None=None) -> list[Equipment]:
    with Session() as session:
        stmt = select(Equipment)
        if model is not None:
            stmt = stmt.where(Equipment.model == model)
        if year is not None:
            stmt = stmt.where(Equipment.year == year)
        if vin is not None:
            stmt = stmt.where(Equipment.vin == vin)

        return list(session.scalars(stmt).all())

# Deletes an equipment record from the database after the service layer has determined that removal is permitted
def delete_equipment(id:Uuid):
    with Session() as session:
        deleteEquipment = session.get(Equipment, id)
        if deleteEquipment is None:
            raise WrongFieldError("Equipment doesn't exist")

        session.delete(deleteEquipment)
        session.commit()