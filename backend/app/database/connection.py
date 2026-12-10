from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


@lru_cache
def get_session_factory():
    engine = create_engine(get_settings().sqlalchemy_url, pool_pre_ping=True)
    return sessionmaker(bind=engine, expire_on_commit=False)


def get_db():
    with get_session_factory()() as db:
        yield db
