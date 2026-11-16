#imports and from
from collections.abc import Sequence
from uuid import UUID

from flask import session
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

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
def get_equipment_by_vin_repo(vin:str):
        #search by id
    with Session() as session:
        equipment = session.scalar(select(Equipment).where(Equipment.vin==vin))

        if equipment is None:
            raise WrongFieldError("Equipment doesn't exist")
        
        return equipment

# Retrieves equipment records matching the provided search criteria.
def filter_equipment_repo(make: str|None=None,model:str|None=None, year:int|None=None, vin:str|None=None) -> Sequence[Equipment] | None:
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

def search_equipment_repo(term: str | None = None) -> Sequence[Equipment]:
    query = select(Equipment).order_by(Equipment.id)

    if term and term:
        for word in term.split():
            pattern = f"%{word}%"
            query = query.where(or_(
                Equipment.make.ilike(pattern),
                Equipment.model.ilike(pattern),
                Equipment.vin.ilike(pattern),
            ))

    return session.scalars(query).all()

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


# Delete Equipment repository function called when needed to delete an equipment item.
def delete_equipment_repo(equipmentId: UUID|str|None=None,vin:str|None=None):
    if vin is not None and not isinstance(vin, str):
        raise WrongFieldError("vin must be a string")

    vin=(vin or "").strip() or None

    if isinstance(equipmentId, str):
            try:
                equipmentId = UUID(equipmentId.strip())
            except ValueError as exc:
                raise WrongFieldError("Customer ID must be a UUID") from exc
    elif equipmentId is not None and not isinstance(equipmentId, UUID):
        raise WrongFieldError("Equipment ID must be a UUID")

        if vin is None and equipmentId is None:
            raise WrongFieldError(
            "Must provide either Customer ID or Customer Email"
        )

    with Session() as session:
        if equipmentId is not None:
                    equipment=session.get(Equipment,equipmentId)
                    if equipment is None:
                        raise ValidationError("No Customer found with that ID")
                    if vin is not None:
                        if equipment.work_orders:
                            raise ValidationError("Cannot delete equipment with linked work order, Deactivate instead")
                        if equipment.id != equipmentId:
                            raise ValidationError("equipment id does not match the id on equipment profile")
                        session.delete(equipment)
                        session.commit()
                        return
                    else:
                        if equipment.work_orders:
                            raise ValidationError("Cannot delete customer with linked Equipment, Deactivate instead")
                        session.delete(equipment)
                        session.commit()
        else:
            query=select(Equipment).where(Equipment.vin==vin)
            equipment = session.scalar(query)
            if equipment is None:
                raise WrongFieldError("No equipment found with that vin")
            if equipment.work_orders:
                raise ValidationError("Cannot delete customer with linked work order, Deactivate instead")
            session.delete(equipment)
            session.commit()