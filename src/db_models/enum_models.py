import enum


class PreferredContactMethod(str, enum.Enum):
    EMAIL='Email'
    HOME_PHONE='Home_Phone'
    CELL_PHONE='Cell_Phone'

class PriorityLevel(str,enum.Enum):
    IMMEDIATE='Immediate'
    HIGH= 'High'
    STANDARD= 'Standard'
    LOW= 'Low'

    @property
    def label(self):
        return self.name.title()

    @property
    def badge_class(self):
        return "badge-" + self.name.lower()

class WorkOrderStatus(str, enum.Enum):
    PENDING_APPROVAL='Pending_Approval'
    NOT_STARTED='Not_Started'
    IN_PROGRESS='In_Progress'
    AWAITING_PARTS='Awaiting_Parts'
    REPAIR_COMPLETE='Repair_Complete'
    AWAITING_CUSTOMER_PICKUP='Awaiting_Customer_Pickup'
    AWAITING_CUSTOMER_DELIVERY='Awaiting_Customer_Delivery'
    INVOICED='Invoiced'
    CLOSED_OUT='Closed_Out'

    @property
    def label(self):
        return self.name.replace("_", " ").title()

    @property
    def badge_class(self):
        return "badge-" + self.name.replace("_", "-").lower()
