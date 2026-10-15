#imports
from sqlalchemy import select
from Database.database_engine import Session
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from DB_Models import work_orders


# Creates and stores a new work order record in the database.
def add_work_order():
    #adding a work order to the database
    pass

# Retrieves a single work order using its unique work order ID.
def get_work_order_by_id():
    #getting a work order by id
    pass

# Retrieves one or more work orders that match the provided search or filter criteria.
def search_work_orders(equipement):
    #search for a work order by customer name
    with Session() as session:
        workOrderSearch=select(work_orders).where(work_orders.equipment == equipement
        ).order_by(work_orders.id)

        return session.scalars(workOrderSearch).all()

# Saves changes made to an existing work order record in the database.%
def update_work_order():
    #update work order information
    pass
