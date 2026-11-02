#imports and from
from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from database.database_engine import Session
from db_models import Equipment
from error_handling.error_main import *


# Creates and stores a new equipment record in the database with its customer relationship.
def add_equipment_repo(make:str,model:str,year:int,vin:str, customer_id:UUID):
    #addEquipment
    with Session() as session:
        # Add the equipment to the database
        equipment = Equipment(make=make, model=model, year=year, vin=vin,customer_id=customer_id)

        try:
            session.add(equipment)
            session.flush()
            equipment_id = equipment.id
            session.commit()

        except IntegrityError as exc:
            session.rollback()

            if str(exc.orig) == "UNIQUE constraint failed: equipment.vin":
                raise DuplicateError(
                    "Equipment VIN already exists"
                ) from exc

            raise

        return equipment_id


# Retrieves a single equipment record using its unique equipment ID, including the information needed to review its relationships.
def get_equipment_by_id_repo(id:UUID):
        #search by id
    with Session() as session:
        getEquipment = session.get(Equipment, id)

        if getEquipment is None:
            raise WrongFieldError("Equipment doesn't exist")
        
        return getEquipment

# Retrieves equipment records matching the provided search criteria.
def search_equipment_repo(make: str|None=None,model:str|None=None, year:int|None=None, vin:str|None=None) -> Sequence[Equipment] | None:
    with Session() as session:
        stmt = select(Equipment)
        if make is not None:
            stmt=stmt.where(Equipment.make==make)
        if model is not None:
            stmt = stmt.where(Equipment.model == model)
        if year is not None:
            stmt = stmt.where(Equipment.year == year)
        if vin is not None:
            stmt = stmt.where(Equipment.vin == vin)

        return session.scalars(stmt).all()



# Deletes an equipment record from the database after the service layer has determined that removal is permitted
def deactivate_equipment_repo(id:UUID|None=None,vin:str|None=None):
    with Session() as session:
        if id is None and vin is None:
            raise WrongFieldError("No ID or VIN was provided")
        if id is not None:
            equipment = session.get(Equipment, id)
            if equipment is None:
                raise WrongFieldError("Equipment doesn't exist with that ID")
            equipment.is_active=False

            session.flush()
            session.refresh(equipment)
            
            if equipment.is_active is True:
                raise ValidationError("Equipment was not deactivated")
        
        elif vin is not None:
            equipment=session.scalar(select(Equipment).where(Equipment.vin==vin))
            if equipment is None:
                raise WrongFieldError("Equipment doesn't exist with that VIN")
            equipment.is_active=False

            session.flush()
            session.refresh(equipment)
            if equipment.is_active is True:
                raise ValidationError("Equipment was not deactivated")

        session.commit()