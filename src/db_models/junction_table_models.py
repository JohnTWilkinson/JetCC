from sqlalchemy import Column, ForeignKey, Table

from db_models.base import Base

role_user_table = Table(
    'role_user_table',
    Base.metadata,
    Column('user_id', ForeignKey('users.id'), primary_key=True),
    Column('role_id', ForeignKey('user_roles.id'), primary_key=True)
)
