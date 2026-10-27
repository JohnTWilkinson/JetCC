#imports
from sqlalchemy import Uuid, select
from sqlalchemy.exc import SQLAlchemyError

from database.database_engine import Session
from db_models import WorkOrder
from error_handling.error_main import *

#from db_models.enum_models import WorkOrderStatus, PriorityLevel

# Creates and stores a new work order record in the database.
def add_work_order_repo(customer_complaint: str, equipement_id: Uuid):
    #adding a work order to the database
    with Session() as session:

        #Create the customer record first
        addWork = WorkOrder(customer_complaint=customer_complaint, equipement_id=equipement_id)

        session.add(addWork)

        session.flush()
        session.commit()

        addWork_id = addWork.id

        if addWork != []:
            return addWork_id
        else:
            raise DuplicateError("Failed to add work order") from e


# Retrieves one or more work orders that match the provided search or filter criteria.
def search_work_orders_repo(equipment):
    #search for a work order by customer name
    with Session() as session:
        workOrderSearch=select(WorkOrder).where(WorkOrder.equipment == equipment).order_by(WorkOrder.id)

        if workOrderSearch != []:
            return session.scalars(workOrderSearch).all()
        else:
            raise WrongFieldError("Failed to search work order") from e
    
# Saves changes made to an existing work order record in the database.%
def update_work_order_repo(id:Uuid,status, priority, customer_complaint, diagnosis, reoair_notes):
    #ONly id is required
    #update work order information
    pass
