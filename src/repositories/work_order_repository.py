#imports
from sqlalchemy import Uuid, select
from sqlalchemy.exc import SQLAlchemyError

from database.database_engine import Session
from db_models import WorkOrder

#from db_models.enum_models import WorkOrderStatus, PriorityLevel

# Creates and stores a new work order record in the database.
def add_work_order_repo(customer_complaint: str, equipement_id: Uuid):
    try:
        #adding a work order to the database
        with Session() as session:

            #Create the customer record first
            addWork = WorkOrder(customer_complaint=customer_complaint, equipement_id=equipement_id)

            session.add(addWork)

            session.flush()
            session.commit()

            addWork_id = addWork.id

        return addWork_id

    except SQLAlchemyError as e:
        raise RuntimeError("Failed to add work order") from e

# Retrieves a single work order using its unique work order ID.
def get_work_order_by_id_repo():
    #getting a work order by id
    pass

# Retrieves one or more work orders that match the provided search or filter criteria.
def search_work_orders_repo(equipment):
    try:

        #search for a work order by customer name
        with Session() as session:
            workOrderSearch=select(WorkOrder).where(WorkOrder.equipment == equipment
            ).order_by(WorkOrder.id)

        return session.scalars(workOrderSearch).all()
    
    except SQLAlchemyError as e:
            raise RuntimeError("Failed to search work order") from e
    

# Saves changes made to an existing work order record in the database.%
def update_work_order_repo():

    #update work order information
    pass
