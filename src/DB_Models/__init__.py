#Register all models with the shared SQLAlchemy metadata
from DB_Models.base import Base
from DB_Models.brands import Brand
from DB_Models.customer import Customer
from DB_Models.customer_address import Customer_Address
from DB_Models.equipment import Equipment
from DB_Models.equipment_type import EquipmentType
from DB_Models.user import User
from DB_Models.user_roles import UserRole
from DB_Models.work_orders import WorkOrder
from DB_Models.inventory import Inventory
