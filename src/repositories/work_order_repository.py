#imports
from datetime import UTC, datetime
from uuid import UUID

from flask import session
from sqlalchemy import Sequence, or_, select
from sqlalchemy.exc import IntegrityError

from database.database_engine import Session
from db_models import WorkOrder
from db_models.enum_models import PriorityLevel, WorkOrderStatus
from error_handling.error_main import *
from repositories.users_repository import search_user_repo


# Creates and stores a new work order record in the database.
def add_work_order_repo(customer_complaint: str, equipment_id: UUID, username:str):
    if any(value is None for value in(customer_complaint,equipment_id,username)):
        raise WrongFieldError("customer complaint, equipment id or created by username is empty")
    #adding a work order to the database
    with Session() as session:
        user=search_user_repo(username=username)
        if not user:
            raise ValidationError("Created by user could not be found")
        if len(user)>1:
            raise ValidationError("More than 1 user with that username was found")
        user_id=user[0].id

        try:
            #Create the customer record first
            addWork = WorkOrder(customer_complaint=customer_complaint, equipment_id=equipment_id,created_by_id=user_id)

            session.add(addWork)
            session.flush()

            addWork_id = addWork.id

            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise ValidationError("Work order could not be saved.")from exc
        return addWork_id



# Retrieves one or more work orders that match the provided search or filter criteria.
def search_work_orders_repo(status:WorkOrderStatus|None=None, priority:PriorityLevel|None=None, workOrderId:UUID|None=None, equipmentId:UUID|None=None):
    if all(value is None for value in(status,priority,workOrderId,equipmentId)):
        raise WrongFieldError("Information was not provided")
    #search for a work order by customer name
    with Session() as session:
        query=select(WorkOrder).order_by(WorkOrder.id)
        if workOrderId is not None:
            query=query.where(WorkOrder.id==workOrderId)
        if equipmentId is not None:
            query=query.where(WorkOrder.equipment_id==equipmentId)
        if status is not None:
            query=query.where(WorkOrder.status==status)
        if priority is not None:
            query=query.where(WorkOrder.priority==priority)

        return session.scalars(query).all()

def search_inventory_parts_repo(term: str | None = None) -> Sequence[WorkOrder]:
    query = select(WorkOrder).order_by(WorkOrder.id)

    if term and term:
        for word in term.split():
            pattern = f"%{word}%"
            query = query.where(or_(
                WorkOrder.customer_name.ilike(pattern),
                WorkOrder.equipment_name.ilike(pattern),
                WorkOrder.part_number.ilike(pattern),
            ))
            
    return session.scalars(query).all()


# Saves changes made to an existing work order record in the database.%
def update_work_order_repo(id:UUID, status:WorkOrderStatus|None=None, 
                            priority:PriorityLevel|None=None, customer_complaint:str|None=None, 
                            diagnosis:str|None=None, repair_notes:str|None=None):
    
    if status is not None and not isinstance(status,WorkOrderStatus):
        raise WrongFieldError("Invalid work order status")

    if priority is not None and not isinstance(priority,PriorityLevel):
        raise WrongFieldError("Invalid Priority Level")
    
    #Only id is required
    #update work order information
    with Session() as session:
        UpdateOrder = session.get(WorkOrder, id)
        if not UpdateOrder:
            raise WrongFieldError("Work order doesn't exist")

        orderUpdate = {
            "status": status,
            "priority": priority,
            "customer_complaint": customer_complaint,
            "diagnosis": diagnosis,
            "repair_notes": repair_notes}

        for field, value in orderUpdate.items():
            if value is not None:
                setattr(UpdateOrder, field, value)

        if UpdateOrder.status==WorkOrderStatus.CLOSED_OUT:
            if UpdateOrder.closed_at is None:
                UpdateOrder.closed_at=datetime.now(UTC)
        else:
            UpdateOrder.closed_at=None

        session.commit()
        session.refresh(UpdateOrder)
        return UpdateOrder
