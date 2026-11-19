#imports
from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from database.database_engine import Session
from db_models import Equipment, WorkOrder
from db_models.enum_models import PriorityLevel, WorkOrderStatus
from error_handling.error_main import *
from repositories.users_repository import filter_user_repo


# Creates and stores a new work order record in the database.
def add_work_order_repo(customer_complaint: str, equipment_id: UUID, username:str):
    if any(value is None for value in(customer_complaint,equipment_id,username)):
        raise WrongFieldError("customer complaint, equipment id or created by username is empty")
    #adding a work order to the database
    with Session() as session:
        user=filter_user_repo(username=username)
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
def filter_work_orders_repo(status:WorkOrderStatus|None=None, priority:PriorityLevel|None=None, workOrderId:UUID|None=None, equipmentId:UUID|None=None):
    if all(value is None for value in(status,priority,workOrderId,equipmentId)):
        raise WrongFieldError("Information was not provided")
    #search for a work order by customer name
    with Session() as session:
        query=select(WorkOrder).order_by(WorkOrder.id).options(selectinload(WorkOrder.equipment).selectinload(Equipment.customer))
        if workOrderId is not None:
            query=query.where(WorkOrder.id==workOrderId)
        if equipmentId is not None:
            query=query.where(WorkOrder.equipment_id==equipmentId)
        if status is not None:
            query=query.where(WorkOrder.status==status)
        if priority is not None:
            query=query.where(WorkOrder.priority==priority)

        return session.scalars(query).all()

def search_work_orders_repo(term: str | None = None) -> Sequence[WorkOrder] | None:
    with Session() as session:
        query = select(WorkOrder).order_by(WorkOrder.id).options(selectinload(WorkOrder.equipment).selectinload(Equipment.customer))


        if term:
            for word in term.split():
                pattern = f"%{word}%"
                query = query.where(or_(
                    WorkOrder.status.ilike(pattern),
                    WorkOrder.customer_complaint.ilike(pattern),
                    WorkOrder.repair_notes.ilike(pattern),
                    WorkOrder.diagnosis.ilike(pattern),
                    WorkOrder.priority.ilike(pattern)
                ))

        return session.scalars(query).all()
    
def list_all_work_orders_repo():
    with Session() as session:
        query=select(WorkOrder).options(selectinload(WorkOrder.equipment).selectinload(Equipment.customer)).order_by(WorkOrder.id)
        return session.scalars(query).all()

# Saves changes made to an existing work order record in the database.%
def update_work_order_repo(id:UUID, status:WorkOrderStatus|None=None, 
                            priority:PriorityLevel|None=None, customer_complaint:str|None=None, 
                            diagnosis:str|None=None, repair_notes:str|None=None):
    
    if status is not None and not isinstance(status,WorkOrderStatus):
        raise WrongFieldError("Invalid work order status")

    if priority is not None and not isinstance(priority,PriorityLevel):
        raise WrongFieldError("Invalid Priority Level")

    orderUpdate = {
        "status": status,
        "priority": priority,
        "customer_complaint": customer_complaint,
        "diagnosis": diagnosis,
        "repair_notes": repair_notes,
    }
    orderUpdate = {field: value for field, value in orderUpdate.items() if value is not None}
    for field in ("customer_complaint", "diagnosis", "repair_notes"):
        if field in orderUpdate:
            value = orderUpdate[field]
            if not isinstance(value, str):
                raise WrongFieldError(f"{field.replace('_', ' ').capitalize()} must be a string")
            value = value.strip()
            if field == "customer_complaint" and not value:
                raise WrongFieldError("Customer complaint cannot be blank")
            orderUpdate[field] = value or None
    
    #Only id is required
    #update work order information
    with Session() as session:
        UpdateOrder = session.get(WorkOrder, id)
        if not UpdateOrder:
            raise WrongFieldError("Work order doesn't exist")

        for field, value in orderUpdate.items():
            setattr(UpdateOrder, field, value)

        if UpdateOrder.status==WorkOrderStatus.CLOSED_OUT:
            if UpdateOrder.closed_at is None:
                UpdateOrder.closed_at=datetime.now(UTC)
        else:
            UpdateOrder.closed_at=None

        session.commit()
        session.refresh(UpdateOrder)
        return UpdateOrder


# Deletes a work order without removing its equipment or creator.
def delete_work_order_repo(workOrderId: UUID|str|None=None) -> None:
    if isinstance(workOrderId, str):
        try:
            workOrderId = UUID(workOrderId.strip())
        except ValueError as exc:
            raise WrongFieldError("Work order ID must be a UUID") from exc
    elif workOrderId is not None and not isinstance(workOrderId, UUID):
        raise WrongFieldError("Work order ID must be a UUID")

    if workOrderId is None:
        raise WrongFieldError("Work order ID must be provided")

    with Session() as session:
        work_order = session.get(WorkOrder, workOrderId)
        if work_order is None:
            raise ValidationError("No work order found with that ID")

        session.delete(work_order)
        session.commit()


def get_work_order_by_id_repo(workOrderId: UUID):
    with Session() as session:
        return session.get(
            WorkOrder,
            workOrderId,
            options=[
                selectinload(WorkOrder.equipment).selectinload(Equipment.customer),
                selectinload(WorkOrder.created_by),
            ],
        )
