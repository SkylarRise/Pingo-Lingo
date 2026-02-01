from decouple import config
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    config("PG_LINK"),
    echo=False,
    future=True,
)

Session = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)