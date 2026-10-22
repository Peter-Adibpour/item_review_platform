import os
from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/item_review"
)
ECHO_SQL = os.getenv("DATABASE_ECHO_SQL", "false").lower() == "true"

engine = create_engine(DATABASE_URL, echo=ECHO_SQL)
session_factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

def get_db() -> Generator[Session, None, None]:
    with session_factory() as session:
        yield session