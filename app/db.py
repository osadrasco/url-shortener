from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


def create_sqlite_engine(db_url: str):
    connect_args = {}
    if db_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    return create_engine(db_url, connect_args=connect_args)


class Base(DeclarativeBase):
    pass


def get_sessionmaker(db_url: str):
    engine = create_sqlite_engine(db_url)
    return sessionmaker(bind=engine, expire_on_commit=False, class_=Session), engine
