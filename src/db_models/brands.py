import uuid
from typing import TYPE_CHECKING

from . import junction_table_models

if TYPE_CHECKING:
    from .equipment import Equipment
    from .equipment_type import EquipmentType

from sqlalchemy import String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Brand(Base):
    __tablename__: str="brands"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(),nullable=False, unique=True)

    #Relationships
    equipment_types: Mapped[list['EquipmentType']] = relationship(
        secondary=junction_table_models.brand_type_table,
        back_populates='brands'
    )
    equipment: Mapped[list['Equipment']] = relationship(back_populates='brand')
