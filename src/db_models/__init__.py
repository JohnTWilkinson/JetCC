# Register all models with the shared SQLAlchemy metadata
from db_models.base import Base
from db_models.customer import Customer
from db_models.equipment import Equipment
from db_models.inventory import Inventory
from db_models.user import User
from db_models.user_roles import UserRole
from db_models.work_orders import WorkOrder

__all__ = [
    "Base",
    "Customer",
    "Equipment",
    "Inventory",
    "User",
    "UserRole",
    "WorkOrder",
]