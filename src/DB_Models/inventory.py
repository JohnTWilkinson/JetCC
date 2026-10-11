from sqlalchemy import String, ForeignKey, Uuid, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import uuid
from .base import Base

from typing import TYPE_CHECKING

class Inventory(Base):
    __tablename__: str = 'inventory_items'

    id: Mapped[uuid.UUID] = mapped_column(Uuid,primary_key=True, default_factory=uuid.uuid4)
    part_name: Mapped[str] = mapped_column(String(),nullable=False)
    part_number: Mapped[str] = mapped_column(String(), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    location: Mapped[str] = mapped_column(String(), nullable=True)

