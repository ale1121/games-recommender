from sqlalchemy import create_engine, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings


DB_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password,
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name
)

engine = create_engine(DB_URL)

session = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_session():
    with session() as s:
        yield s

def init_db():
    from app.db import models
    Base.metadata.create_all(bind=engine)
