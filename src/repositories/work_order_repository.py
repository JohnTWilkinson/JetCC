#imports
from uuid import UUID

from sqlalchemy import select

from database.database_engine import Session
from db_models import WorkOrder
from db_models.enum_models import PriorityLevel, WorkOrderStatus
from error_handling.error_main import *


# Creates and stores a new work order record in the database.
def add_work_order_repo(customer_complaint: str, equipment_id: UUID):
    #adding a work order to the database
    with Session() as session:

        #Create the customer record first
        addWork = WorkOrder(customer_complaint=customer_complaint, equipment_id=equipment_id)

        session.add(addWork)

        session.flush()
        session.commit()

        addWork_id = addWork.id

        if addWork != []:
            return addWork_id
        else:
            raise DuplicateError("Failed to add work order")


# Retrieves one or more work orders that match the provided search or filter criteria.
def search_work_orders_repo(status:WorkOrderStatus|None=None, priority:PriorityLevel|None=None, workOrderId:UUID|None=None, equipmentId:UUID|None=None):
    if all(value is None for value in(status,priority,workOrderId,equipmentId)):
        raise WrongFieldError("Information was not provided")
    #search for a work order by customer name
    with Session() as session:
        query=select(WorkOrder).order_by(WorkOrder.id)
        if workOrderId is not None:
            query=query.where(WorkOrder.id==workOrderId)
            return session.scalars(query).all()
        if equipmentId is not None:
            query=query.where(WorkOrder.equipment_id==equipmentId)
        if status is not None:
            query=query.where(WorkOrder.status==status)
        if priority is not None:
            query=query.where(WorkOrder.priority==priority)

        results=session.scalars(query).all()
        if results is None:
            raise ValidationError("No Equipment found with the provided information")
        else:
            return results
    
# Saves changes made to an existing work order record in the database.%
def update_work_order_repo(id:UUID, status:WorkOrderStatus|None=None, 
                            priority:PriorityLevel|None=None, customer_complaint:str|None=None, 
                            diagnosis:str|None=None, repair_notes:str|None=None):
    #ONly id is required
    #update work order information
    with Session() as session:
        UpdateOrder = session.get(WorkOrder, id)
        if UpdateOrder is None:
            return WrongFieldError("Work order doesn't exist")

        orderUpdate = {
            "status": status,
            "priority": priority,
            "customer_complaint": customer_complaint,
            "diagnosis": diagnosis,
            "repair_notes": repair_notes}

        for field, value in orderUpdate.items():
            if value is not None:
                setattr(UpdateOrder, field, value)
        session.commit()
        return UpdateOrder
