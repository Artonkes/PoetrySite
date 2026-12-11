from typing import Annotated

from fastapi import Depends
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import (
    DATABASE_URL,
    DB_HOST,
    DB_NAME,
    DB_PASS,
    DB_PORT,
    DB_USER,
    SQL_ECHO,
    TEST_DATABASE,
    USE_POSTGRES,
)


class Base(DeclarativeBase):
    pass


def _build_database_url() -> str | URL:
    if DATABASE_URL:
        return DATABASE_URL

    if USE_POSTGRES:
        return URL.create(
            "postgresql+asyncpg",
            username=DB_USER,
            password=DB_PASS,
            host=DB_HOST or "db",
            port=int(DB_PORT) if DB_PORT else 5432,
            database=DB_NAME,
        )

    return TEST_DATABASE


engine = create_async_engine(url=_build_database_url(), echo=SQL_ECHO)

new_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with new_session() as session:
        yield session


SessionDepend = Annotated[AsyncSession, Depends(get_session)]
