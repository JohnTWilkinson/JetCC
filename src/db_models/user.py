import datetime
import uuid
from typing import TYPE_CHECKING
from . import junction_table_models

if TYPE_CHECKING:
    from .user_roles import UserRole
    from .work_orders import WorkOrder

#Imports
from flask_login import UserMixin
from sqlalchemy import String, Uuid, DateTime,Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from .base import Base
from typing import List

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
    # type checker ignore flag is set on the following line, because UserMixin for the login system has this field already, so python complains
    is_active: Mapped[bool]=mapped_column(Boolean, default=True, nullable=False) # pyright: ignore[reportIncompatibleMethodOverride]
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
    work_orders_created: Mapped[List['WorkOrder']] = relationship(back_populates='created_by')
    roles: Mapped[List['UserRole']] = relationship(
        secondary=junction_table_models.role_user_table,
        back_populates='users'
    )
