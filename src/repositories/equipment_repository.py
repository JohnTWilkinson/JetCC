#imports and from
from sqlalchemy import Uuid, select
from sqlalchemy.exc import SQLAlchemyError

from database.database_engine import Session
from db_models import Equipment


# Creates and stores a new equipment record in the database with its customer relationship.
def add_equipment_repo(customer_id:Uuid):
    try:
        #addEquipment
        with Session() as session:
            # Add the equipment to the database
            addEquipment = Equipment(customer_id=customer_id)

            session.add(addEquipment)

            session.flush()
            session.commit()
            
            addEquipment_id = addEquipment.id

        return addEquipment_id
    except SQLAlchemyError as e:
        raise RuntimeError ("Failed to add equipment") from e

# Retrieves a single equipment record using its unique equipment ID, including the information needed to review its relationships.
def get_equipment_by_id_repo():
    pass

# Retrieves equipment records matching the provided search criteria.
def search_equipment_repo():
    pass

# Deletes an equipment record from the database after the service layer has determined that removal is permitted
def delete_equipment():
    pass
