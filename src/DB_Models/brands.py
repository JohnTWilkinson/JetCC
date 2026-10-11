import datetime
import uuid
from typing import TYPE_CHECKING
from . import junction_table_models

if TYPE_CHECKING:
    from .equipment_type import EquipmentType
    from .equipment import Equipment

from sqlalchemy import String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base
from typing import List


class Brand(Base):
    __tablename__: str="brands"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default_factory=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(),nullable=False)

    #Relationships
    equipment_type: Mapped[List['EquipmentType']] = relationship(
        secondary=junction_table_models.brand_type_table,
        back_populates='brand'
    )
    equipment: Mapped[List['Equipment']] = relationship(back_populates='brand')
