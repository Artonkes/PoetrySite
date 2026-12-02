from fastapi import APIRouter

from app.database import SessionDepend
from app.schemas.poetry_schemes import PoetrySchema, PoetryUpdate
from app.services.poetry_servises import (
    create,
    delete,
    get_all_id,
    get_by_id,
    update,
)

router = APIRouter(prefix="/api/poetry/v1", tags=["Poetry"])


#crud funtions
@router.post("/create/")
async def create_poetry(poetry: PoetrySchema, session: SessionDepend):
    new_poetry = await create(session=session, schema=poetry.model_dump())
    return {"detail": new_poetry}


@router.get("/get/{poetry_id}/")
async def get_poetry_by_id(poetry_id: int, session: SessionDepend):
    poetry = await get_by_id(session=session, id=poetry_id)
    return {"detail": poetry}


@router.get("/get_all_poetry/")
async def get_all(session: SessionDepend):
    poetry = await get_all_id(session=session)
    return {"detail": poetry}


@router.put("/update/{poetry_id}/")
async def update_poetry(session: SessionDepend, poetry_id: int, poetru_update: PoetryUpdate):
    poetry = await update(session=session, id=poetry_id, obj=poetru_update.model_dump())
    return {"detail": poetry}


@router.delete("/delete/{poetry_id}/")
async def delete_poetry(poetry_id: int, session: SessionDepend):
    await delete(session=session, id=poetry_id)
    return {"detail": "Poetry deleted"}



#nice functions
@router.get("/search_poetry/{poetry}")
async def search_poetry(poetry: str):
    pass