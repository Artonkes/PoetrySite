# crud/base.py
from typing import Generic, List, Type, TypeVar

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")


class CRUDBase(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model


    async def get_all(self, session: AsyncSession) -> List[ModelType]:
        result = await session.execute(
            select(self.model)
        )

        return result.scalars().all()


    async def get_by_id(
        self, session: AsyncSession, id: int | None = None, name: str | None = None
    ) -> ModelType:

        if id is not None:
            condition = self.model.id == id
        elif name is not None:
            condition = self.model.name == name
        else:
            raise ValueError("Either id or name must be provided")

        result = await session.execute(
            select(self.model).where(condition)
        )

        obj = result.scalar_one_or_none()
        if obj is None:
            raise HTTPException(
                status_code=404, detail=f"{self.model.__name__} not found"
            )
        return obj


    async def create(self, session: AsyncSession, obj_in: dict) -> ModelType:
        obj = self.model(**obj_in)
        session.add(obj)
        await session.commit()
        await session.refresh(obj)
        return obj
        


    async def update(self, session: AsyncSession, id: int, obj_in: dict) -> ModelType:
        obj = await self.get_by_id(session, id)
        for field, value in obj_in.items():
            setattr(obj, field, value)
        await session.commit()
        await session.refresh(obj)
        return obj


    async def delete(self, session: AsyncSession, id: int) -> None:
        obj = await self.get_by_id(session, id)
        await session.delete(obj)
        await session.commit()
