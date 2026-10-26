import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from db_models.base import Base

if TYPE_CHECKING:
    from .brands import Brand
    from .customer import Customer
    from .equipment_type import EquipmentType
    from .work_orders import WorkOrder


class Equipment(Base):
    __tablename__: str="equipment"

    id: Mapped[uuid.UUID] = mapped_column(Uuid,primary_key=True, default=uuid.uuid4)
    model: Mapped[str] = mapped_column(String())
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    serial_number: Mapped[str | None] = mapped_column(String(), nullable=True)
    vin: Mapped[str | None] = mapped_column(String(), nullable=True)
    created_at: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    #Relationships
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('customers.id'))
    customer: Mapped['Customer'] = relationship(back_populates='equipment')
    work_orders: Mapped[list['WorkOrder']] = relationship(back_populates='equipment')
    brand_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("brands.id"), nullable=False)
    brand: Mapped['Brand']= relationship(back_populates='equipment')
    equipment_type_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('equipment_types.id'), nullable=False)
    equipment_type: Mapped['EquipmentType'] = relationship(back_populates='equipment')
