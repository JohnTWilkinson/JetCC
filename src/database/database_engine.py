# This file handles all the connections with SQLAlchemy and SQLite
#Imports
import os

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

#looks for DATABASE_URL in environment otherwise defaults to sqlite.
#setup for use of networking future goal 
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "sqlite:///database.db"
)

#creates engine object that is establishes connection to Database
# Need to change echo=False when go to Prod
engine=create_engine(DATABASE_URL, echo=True)

#if using sqlite enforce foreign keys
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

#bridges engine connection and python connection, need to use with Session as session
#will call session.something() to make changes to database
Session=sessionmaker(bind=engine)


#used to initialize the database
def init_db():
    from db_models.base import Base

    Base.metadata.create_all(bind=engine)
