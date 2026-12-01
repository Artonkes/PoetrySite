import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.DataBase.database import Base, engine
from app.Models.models import UsersModel, PoetryModel

import asyncio


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    print("Созданы таблицы:", list(Base.metadata.tables.keys()))

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_db())
