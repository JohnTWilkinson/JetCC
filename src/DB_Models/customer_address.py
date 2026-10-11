import datetime
import uuid
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .customer import Customer

#Imports
from sqlalchemy import String, ForeignKey, Uuid, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from .base import Base


class Customer_Address(Base):
    __tablename__: str= 'customer_addresses'

    id: Mapped[uuid.UUID]=mapped_column(Uuid,primary_key=True)
    address_line_1: Mapped[str] = mapped_column(String(), nullable=False)
    address_line_2: Mapped[str | None] = mapped_column(String(), nullable=True)
    city: Mapped[str] = mapped_column(String(), nullable=False)
    state_province: Mapped[str] = mapped_column(String(), nullable=False)
    postal_code: Mapped[str] = mapped_column(String(), nullable=False)
    county: Mapped[str] = mapped_column(String(), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean())
    is_active: Mapped[bool] = mapped_column(Boolean())
    effective_date: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
    end_date: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_on: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_on: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    #Relationships
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('customers.id'))
    customer: Mapped['Customer'] = relationship(back_populates='addresses')
