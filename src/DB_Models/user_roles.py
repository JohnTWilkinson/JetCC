import datetime
import uuid
from typing import TYPE_CHECKING
from . import junction_table_models

if TYPE_CHECKING:
    from .user import User

from sqlalchemy import String, Uuid, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from .base import Base
from typing import List

class UserRole(Base):
    __tablename__= 'user_roles'

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    role_name: Mapped[str] = mapped_column(String(), nullable=False, unique=True)

    created_at: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    #Relationships
    users: Mapped[List['User']] = relationship(
        secondary=junction_table_models.role_user_table,
        back_populates='roles'
    )
