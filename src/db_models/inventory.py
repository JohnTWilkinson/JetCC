import uuid

from sqlalchemy import CheckConstraint, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from db_models.base import Base


class Inventory(Base):
    __tablename__: str = 'inventory_items'

    __table_args__ = (
        CheckConstraint(
            "quantity >= 0",
            name="check_quantity_nonnegative"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid,primary_key=True, default=uuid.uuid4)
    part_name: Mapped[str] = mapped_column(String(),nullable=False)
    part_number: Mapped[str] = mapped_column(String(), nullable=False, unique=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    location: Mapped[str | None] = mapped_column(String(), nullable=True)

