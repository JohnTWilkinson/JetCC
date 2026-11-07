from collections.abc import Sequence
from uuid import UUID

from error_handling.error_main import ValidationError, WrongFieldError
from repositories.equipment_repository import (
    get_equipment_by_vin_repo,
    search_equipment_repo,
)
from repositories.work_order_repository import *


# create a new work order
def create_work_order(customer_complaint:str, vin:str):
    if customer_complaint is None or vin is None:
        raise WrongFieldError("Customer Complaint or Vin is empty")
    matches=search_equipment_repo(vin=vin)
    
    if not matches:
        raise ValidationError("Equipment could not be found with that VIN")
    if len(matches)>1:
        raise ValidationError("Multiple equipment items found")
    else:
        equipment_id=matches[0].id
        return add_work_order_repo(customer_complaint,equipment_id)


# get a specific work order if they have the equipment information
def get_work_order_by_equipment(make:str|None=None,model:str|None=None,year:int|None=None, vin:str|None=None):
    make=(make or "").strip() or None
    model=(model or "").strip() or None
    vin=(vin or "").strip() or None

    if all(value is None for value in(make,model,year,vin)):
        raise WrongFieldError("Not all equipment information was provided")
    if vin is not None:
        equipment=get_equipment_by_vin_repo(vin)
        if equipment is None:
            raise ValidationError("equipment could not be found with that VIN")
        else:
            return search_work_orders_repo(equipmentId=equipment.id)
    else:
        equipment=search_equipment_repo(make=make,model=model,year=year)
        if equipment is None:
            raise ValidationError("equipment could not be found with the provided Make, Model and Year")
        elif len(equipment)>1:
            raise ValidationError("multiple matches were found with the provided Make, Model and Year")
        else:
            return search_work_orders_repo(equipmentId=equipment[0].id)



# used when all the information isn't available and provides a search function to be able to search by equipment serial, or customer name.
def search_work_orders(status:WorkOrderStatus |None=None, priority:PriorityLevel|None=None, workOrderId: UUID|None=None) -> Sequence[WorkOrder]:
    if all(value is None for value in (status,priority,workOrderId)):
        raise WrongFieldError("No information was provided")

    workOrders=search_work_orders_repo(status=status,priority=priority,workOrderId=workOrderId)
    if workOrders is None:
        raise ValidationError("No work order found with the provided information")
    else:
        return workOrders

# update the information of the work_order. Used for everything except the status and the close out the work order
def update_work_order_details(workOrderId:UUID|None=None, equipmentId:UUID|None=None, status:WorkOrderStatus|None=None,  priority:PriorityLevel|None=None, customer_complaint:str|None=None, 
                            diagnosis:str|None=None, repair_notes:str|None=None) -> None:
    
    customer_complaint=(customer_complaint or "").strip() or None
    diagnosis=(diagnosis or "").strip() or None
    repair_notes=(repair_notes or "").strip() or None

    if all(values is None for values in(workOrderId,status,priority,customer_complaint,diagnosis,repair_notes)):
        raise WrongFieldError("Fields must be provided")

    if workOrderId is not None:
        update_work_order_repo(workOrderId, status=status,priority=priority,customer_complaint=customer_complaint,
                                diagnosis=diagnosis,repair_notes=repair_notes)
        return
    
    workOrder=search_work_orders_repo(equipmentId=equipmentId)
    if not workOrder:
        raise ValidationError("work Order could not be found that matched the provided information")
    elif len(workOrder)>1:
        raise ValidationError("Multiple work orders found with the provided information")
    else:
        update_work_order_repo(id=workOrder[0].id,status=status,priority=priority,customer_complaint=customer_complaint,
                                diagnosis=diagnosis,repair_notes=repair_notes)
        return


# change the work_order status
def change_work_order_status(newStatus:WorkOrderStatus,workOrderId:UUID|None=None,equipmentId:UUID|None=None):
    if workOrderId is None and equipmentId is None:
        raise WrongFieldError("Work order id or equipment id must be provided")
    if workOrderId is not None:
        workOrder=search_work_orders_repo(workOrderId=workOrderId)
        if workOrder is None:
            raise ValidationError("Work order could not be found with that ID")
        elif len(workOrder) >1:
            raise ValidationError("More than 1 work order was found with that ID")
        else:
            workOrder[0].status=newStatus
            return
    if equipmentId is not None:
            workOrder=search_work_orders_repo(equipmentId=equipmentId)
            if workOrder is None:
                raise ValidationError("Work order could not be found with that ID")
            elif len(workOrder) >1:
                raise ValidationError("More than 1 work order was found with that ID")
            else:
                workOrder[0].status=newStatus
                return

# check work_order against completion validation and then close out work order
def complete_work_order(workOrderId:UUID|None=None,equipmentId:UUID|None=None):
    if workOrderId is None and equipmentId is None:
        raise ValidationError("Work order id or equipment id is necessary")
    change_work_order_status(WorkOrderStatus.CLOSED_OUT,workOrderId=workOrderId,equipmentId=equipmentId)
