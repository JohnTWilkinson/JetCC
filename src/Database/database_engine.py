# This file handles all the connections with SQLAlchemy and SQLite
#Imports
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

#looks for DATABASE_URL in .env file otherwise defaults to sqllite.
#setup for use of networking future goal 
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "sqlite:///database.db"
)

#creates engine object that is establishes connection to Database
engine=create_engine(DATABASE_URL, echo=True)

#bridges engine connection and python connection, need to use with Session as session
#will call session.something() to make changes to database
Session=sessionmaker(bind=engine)

#used to initialize the database
def init_db():
    from DB_Models import Base

    Base.metadata.create_all(bind=engine)