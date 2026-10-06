# This file handles all the connections with SQLAlchemy and SQLite
#Imports
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL: str= "sqlite:///database.db"

engine=create_engine(DATABASE_URL, echo=True)

Session=sessionmaker(bind=engine)