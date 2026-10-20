#imports
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from database.database_engine import Session
from db_models import WorkOrder

# Creates and stores a new work order record in the database.
def add_work_order_repo():
    #adding a work order to the database
    pass

# Retrieves a single work order using its unique work order ID.
def get_work_order_by_id_repo():
    #getting a work order by id
    pass

# Retrieves one or more work orders that match the provided search or filter criteria.
def search_work_orders_repo(equipment):
    #search for a work order by customer name
    with Session() as session:
        workOrderSearch=select(WorkOrder).where(WorkOrder.equipment == equipment
        ).order_by(WorkOrder.id)

        return session.scalars(workOrderSearch).all()

# Saves changes made to an existing work order record in the database.%
def update_work_order_repo():
    #update work order information
    pass
