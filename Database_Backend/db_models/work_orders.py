import datetime
import uuid
from typing import TYPE_CHECKING
from . import enum_models

if TYPE_CHECKING:
    from .equipment import Equipment
    from .estimates import Estimate
    from .user import User

#Imports
from sqlalchemy import String, ForeignKey, ForeignKeyConstraint, Uuid, DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from .base import Base
from typing import List

class WorkOrder(Base):
    __tablename__: str= 'work_orders'

    __table_args__ = (
        ForeignKeyConstraint(
            ['approved_estimate_id', 'id'],
            ['estimates.id', 'estimates.work_order_id'],
            name='fk_work_order_approved_estimate',
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    status: Mapped[enum_models.WorkOrderStatus] = mapped_column(Enum(enum_models.WorkOrderStatus, name='work_order_status'),default=enum_models.WorkOrderStatus.NOT_STARTED)
    priority: Mapped[enum_models.PriorityLevel] = mapped_column(Enum(enum_models.PriorityLevel, name='work_order_priority'), default=enum_models.PriorityLevel.STANDARD)
    description: Mapped[str] = mapped_column(String(), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
        )
    approved_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    last_worked_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    ready_for_pickup_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True),nullable=True )
    closed_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)

    #Relationships
    equipment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('equipment.id'), nullable=False)
    equipment: Mapped['Equipment'] = relationship(back_populates='work_orders')
    estimates: Mapped[List['Estimate']] = relationship(back_populates='work_order', foreign_keys='Estimate.work_order_id')
    approved_estimate_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    approved_estimate: Mapped['Estimate | None'] = relationship(
        primaryjoin='and_(WorkOrder.approved_estimate_id == Estimate.id, WorkOrder.id == Estimate.work_order_id)',
        # Only the selected estimate ID is writable through this relationship.
        foreign_keys=[approved_estimate_id],
        post_update=True,
    )
    opened_by_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey('users.id'))
    created_by: Mapped['User'] = relationship(back_populates='work_orders_created')
