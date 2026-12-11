from fastapi import APIRouter

from app.database import SessionDepend
from app.schemas.poetry_schemas import PoetrySchema, PoetryUpdate
from app.services.poetry_servises import (
    create,
    delete,
    get_all_id,
    get_by_id,
    update,
    poetry_feed,
    searches_poetry,
)

from app.services.auth_servises import CurrentUser


router = APIRouter(prefix="/api/poetry/v1", tags=["Poetry"])


#crud funtions
@router.post("/create", include_in_schema=False)
@router.post("/create/")
async def create_poetry(poetry_data: PoetrySchema, session: SessionDepend, current_user: CurrentUser):
    new_poetry = {
        "name": poetry_data.name,
        "text": poetry_data.text,
        "genre": poetry_data.genre,
        "author_id": current_user.id,
    }

    poetry = await create(session=session, schema=new_poetry)
    return poetry


@router.get("/get/{poetry_id}/")
async def get_poetry_by_id(poetry_id: int, session: SessionDepend):
    poetry = await get_by_id(session=session, id=poetry_id)
    return poetry


@router.get("/get_all_poetry/")
async def get_all(session: SessionDepend):
    poetry = await get_all_id(session=session)
    return poetry


@router.put("/update/{poetry_id}/")
async def update_poetry(session: SessionDepend, poetry_id: int, poetru_update: PoetryUpdate):
    poetry = await update(session=session, id=poetry_id, obj=poetru_update.model_dump())
    return poetry


@router.delete("/delete/{poetry_id}/")
async def delete_poetry(poetry_id: int, session: SessionDepend):
    await delete(session=session, id=poetry_id)
    return "Poetry deleted"


#nice functions
@router.get("/search_poetry/{poetry}")
async def search(poetry: str, session: SessionDepend):
    return await searches_poetry(session=session, name_poetry=poetry)


@router.get("/feed_poetry/")
async def feed(session: SessionDepend):
    return await poetry_feed(session=session)