import os

from dotenv import load_dotenv

from sqlalchemy.orm import declarative_base

from sqlalchemy import create_engine

from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("NeonDB_KEY", "postgresql://postgres:Aman123456@localhost/Cloud_Notes")

engine  = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()