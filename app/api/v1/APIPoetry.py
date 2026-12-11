from fastapi import APIRouter, HTTPException, status

from app.database import SessionDepend
from app.schemas.poetry_schemas import PoetrySchema, PoetryUpdate, RatingRead, RatingSchema
from app.services.poetry_servises import (
    create,
    delete,
    get_all_id,
    get_poetry_detail,
    get_rating,
    remove_rating,
    set_rating,
    update,
    poetry_feed,
    searches_poetry,
)

from app.services.auth_servises import CurrentUser, OptionalCurrentUser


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
async def get_poetry_by_id(poetry_id: int, session: SessionDepend, current_user: OptionalCurrentUser):
    poetry = await get_poetry_detail(
        session=session,
        id=poetry_id,
        user_id=current_user.id if current_user else None,
    )
    if poetry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Poetry not found")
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


#rating functions
@router.post("/rate/{poetry_id}/", response_model=RatingRead)
async def rate_poetry(
    poetry_id: int,
    rating: RatingSchema,
    session: SessionDepend,
    current_user: CurrentUser,
):
    result = await set_rating(
        session=session,
        poetry_id=poetry_id,
        user_id=current_user.id,
        value=rating.value,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Poetry not found")
    return result


@router.delete("/rate/{poetry_id}/", response_model=RatingRead)
async def unrate_poetry(poetry_id: int, session: SessionDepend, current_user: CurrentUser):
    result = await remove_rating(
        session=session,
        poetry_id=poetry_id,
        user_id=current_user.id,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Poetry not found")
    return result


@router.get("/rate/{poetry_id}/", response_model=RatingRead)
async def get_poetry_rating(
    poetry_id: int,
    session: SessionDepend,
    current_user: OptionalCurrentUser,
):
    result = await get_rating(
        session=session,
        poetry_id=poetry_id,
        user_id=current_user.id if current_user else None,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Poetry not found")
    return result


#nice functions
@router.get("/search_poetry/{poetry}")
async def search(poetry: str, session: SessionDepend, current_user: OptionalCurrentUser):
    return await searches_poetry(
        session=session,
        name_poetry=poetry,
        user_id=current_user.id if current_user else None,
    )


@router.get("/feed_poetry/")
async def feed(session: SessionDepend, current_user: OptionalCurrentUser):
    return await poetry_feed(
        session=session,
        user_id=current_user.id if current_user else None,
    )
