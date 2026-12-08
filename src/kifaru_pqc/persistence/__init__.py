"""SQLAlchemy persistence support for the Kifaru PQC engine."""

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def engine_for_database_url(database_url: str) -> Engine:
    if database_url.startswith(("postgresql", "sqlite")):
        return create_engine(database_url, pool_pre_ping=True)
    raise ValueError("Unsupported KIFARU_DATABASE_URL scheme")
