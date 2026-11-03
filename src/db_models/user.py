import datetime
import uuid
from typing import TYPE_CHECKING

from . import junction_table_models

from flask_login import UserMixin

if TYPE_CHECKING:
    from .user_roles import UserRole
    from .work_orders import WorkOrder

#Imports
from sqlalchemy import Boolean, DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from .base import Base


class User(UserMixin, Base):
    __tablename__: str= 'users'

    id: Mapped[uuid.UUID]=mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    first_name: Mapped[str]=mapped_column(String(), nullable=False)
    last_name: Mapped[str]=mapped_column(String(), nullable=False)
    username: Mapped[str] = mapped_column(
    String(100),
    unique=True,
    nullable=False,
    index=True
    )
    password_hash: Mapped[str] = mapped_column( 
    String(255),
    nullable=False
    )
    is_active: Mapped[bool]=mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    date_inactive_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    #Relationships
    work_orders_created: Mapped[list['WorkOrder']] = relationship(back_populates='created_by')
    roles: Mapped[list['UserRole']] = relationship(
        secondary=junction_table_models.role_user_table,
        back_populates='users'
    )

    def get_id(self):
        return str(self.id)
