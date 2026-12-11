import argparse
import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import Base, engine
from app.models import PoetryModel, RatingModel, UsersModel  # noqa: F401  (register tables)


async def init_db(drop: bool = False) -> None:
    async with engine.begin() as conn:
        if drop:
            await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    print("Созданы таблицы:", list(Base.metadata.tables.keys()))

    await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Create database tables.")
    parser.add_argument(
        "--drop",
        action="store_true",
        help="Drop all tables before creating them (destroys data!).",
    )
    args = parser.parse_args()
    asyncio.run(init_db(drop=args.drop))


if __name__ == "__main__":
    main()
