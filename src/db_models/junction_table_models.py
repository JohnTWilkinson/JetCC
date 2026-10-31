from sqlalchemy import Column, ForeignKey, Table

from db_models.base import Base

brand_type_table = Table(
    'brand_type_table',
    Base.metadata,
    Column('brand_id', ForeignKey('brands.id'),primary_key=True),
    Column('equipment_type_id', ForeignKey('equipment_types.id'),primary_key=True)
)

role_user_table = Table(
    'role_user_table',
    Base.metadata,
    Column('user_id', ForeignKey('users.id'), primary_key=True),
    Column('role_id', ForeignKey('user_roles.id'), primary_key=True)
)
