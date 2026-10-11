"""Register all models with the shared SQLAlchemy metadata."""
from .base import Base
from .brands import Brand
from .customer import Customer
from .customer_address import Customer_Address
from .equipment import Equipment
from .equipment_type import EquipmentType
from .estimates import Estimate
from .user import User
from .user_roles import UserRole
from .work_orders import WorkOrder
