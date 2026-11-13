import datetime
import uuid
from typing import TYPE_CHECKING

from . import enum_models

if TYPE_CHECKING:
    from .equipment import Equipment

#Imports
from sqlalchemy import Boolean, DateTime, Enum, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from db_models.base import Base


class Customer(Base):
    __tablename__: str = 'customers'

    #fields
    id: Mapped[uuid.UUID]=mapped_column(Uuid,primary_key=True, default=uuid.uuid4)
    first_name: Mapped[str]=mapped_column(String(), nullable=False)
    last_name: Mapped[str]=mapped_column(String(), nullable=False)
    phone_number: Mapped[str]=mapped_column(String(), nullable=False)
    other_phone_number: Mapped[str | None]=mapped_column(String(), nullable=True)
    email: Mapped[str | None]=mapped_column(String(), nullable=False, unique=True)
    street_address: Mapped[str| None]=mapped_column(String(), nullable=False)
    city: Mapped[str| None]=mapped_column(String(), nullable=False)
    state: Mapped[str| None]=mapped_column(String(), nullable=False)
    zip_code: Mapped[str| None]=mapped_column(String(), nullable=False)
    contact_method: Mapped[enum_models.PreferredContactMethod | None] = mapped_column(
        Enum(enum_models.PreferredContactMethod, name='preferred_contact_method'), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    created_on: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_on: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # Relationships
    equipment: Mapped[list['Equipment']] = relationship(back_populates='customer')
