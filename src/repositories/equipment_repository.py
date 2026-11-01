#imports and from
from uuid import UUID

from sqlalchemy import select

from database.database_engine import Session
from db_models import Equipment
from error_handling.error_main import *


# Creates and stores a new equipment record in the database with its customer relationship.
def add_equipment_repo(brand:str,model:str,year:str,vin:str, customer_id:UUID):
    #addEquipment
    with Session() as session:
        # Add the equipment to the database
        equipment = Equipment(brand=brand, model=model, year=year, vin=vin,customer_id=customer_id)

        session.add(equipment)
        session.commit()
            
        equipment_id = equipment.id

        if equipment_id is None:
            raise DuplicateError("Failed to add equipment")
        else:
            return equipment_id

# Retrieves a single equipment record using its unique equipment ID, including the information needed to review its relationships.
def get_equipment_by_id_repo(id:UUID):
        #search by id
    with Session() as session:
        getEquipment = session.get(Equipment, id)

        if getEquipment is None:
            raise WrongFieldError("Equipment doesn't exist")
        
        getEquipment.work_orders
        return getEquipment

# Retrieves equipment records matching the provided search criteria.
def search_equipment_repo(model:str|None=None, year:str|None=None, vin:str|None=None, serialNumber: str |None=None) -> list[Equipment]:
    with Session() as session:
        stmt = select(Equipment)
        if model is not None:
            stmt = stmt.where(Equipment.model == model)
        if year is not None:
            stmt = stmt.where(Equipment.year == year)
        if vin is not None:
            stmt = stmt.where(Equipment.vin == vin)
        if serialNumber is not None:
            stmt =stmt.where(Equipment.serial_number==serialNumber)

        return list(session.scalars(stmt).all())

# Deletes an equipment record from the database after the service layer has determined that removal is permitted
def delete_equipment(id:UUID):
    with Session() as session:
        deleteEquipment = session.get(Equipment, id)
        if deleteEquipment is None:
            raise WrongFieldError("Equipment doesn't exist")

        session.delete(deleteEquipment)
        session.commit()