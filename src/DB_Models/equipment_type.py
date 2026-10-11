import datetime
import uuid
from typing import TYPE_CHECKING
from . import junction_table_models

if TYPE_CHECKING:
    from .brands import Brand
    from .equipment import Equipment

from sqlalchemy import String,Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base
from typing import List


class EquipmentType(Base):
    __tablename__: str="equipment_types"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default_factory=uuid.uuid4)
    equipment_type: Mapped[str] = mapped_column(String(),nullable=False)
    equipment_sub_type: Mapped[str] = mapped_column(String(), nullable=False)

    #Relationships
    brand: Mapped[List['Brand']] = relationship(
        secondary=junction_table_models.brand_type_table,
        back_populates='equipment_type'
    )
    equipment: Mapped[List['Equipment']] = relationship(back_populates='equipment_type')
