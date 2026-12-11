from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.crud import CRUDBase
from app.models import PoetryModel, RatingModel

poetry = CRUDBase(model=PoetryModel)


def _serialize_poem(poem: PoetryModel, user_id: int | None = None) -> dict:
    ratings = poem.ratings or []
    user_rating = 0
    if user_id is not None:
        user_rating = next(
            (rating.value for rating in ratings if rating.user_id == user_id),
            0,
        )

    return {
        "id": poem.id,
        "name": poem.name,
        "text": poem.text,
        "genre": poem.genre,
        "create_at": poem.create_at,
        "author_id": poem.author_id,
        "author_name": poem.author.name,
        "rating_score": sum(rating.value for rating in ratings),
        "rating_count": len(ratings),
        "rating_up": sum(1 for rating in ratings if rating.value == 1),
        "rating_down": sum(1 for rating in ratings if rating.value == -1),
        "user_rating": user_rating,
    }


def _with_relations():
    return (
        selectinload(PoetryModel.author),
        selectinload(PoetryModel.ratings),
    )


async def searches_poetry(session, name_poetry, user_id: int | None = None):
    result = await session.execute(
        select(PoetryModel)
        .options(*_with_relations())
        .where(PoetryModel.name == name_poetry)
    )

    poems = result.scalars().all()

    if not poems:
        return None

    return [_serialize_poem(poem, user_id) for poem in poems]


async def poetry_feed(session, user_id: int | None = None):
    result = await session.execute(
        select(PoetryModel)
        .options(*_with_relations())
    )

    poems = result.scalars().all()

    return [_serialize_poem(poem, user_id) for poem in poems]


async def get_poetry_detail(session, id: int, user_id: int | None = None):
    result = await session.execute(
        select(PoetryModel)
        .options(*_with_relations())
        .where(PoetryModel.id == id)
    )

    poem = result.scalar_one_or_none()
    if poem is None:
        return None

    return _serialize_poem(poem, user_id)


#rating functions
async def get_rating(session, poetry_id: int, user_id: int | None = None) -> dict | None:
    poem = await session.get(PoetryModel, poetry_id)
    if poem is None:
        return None

    result = await session.execute(
        select(
            func.coalesce(func.sum(RatingModel.value), 0),
            func.count(RatingModel.id),
        ).where(RatingModel.poetry_id == poetry_id)
    )
    score, count = result.one()

    user_rating = 0
    if user_id is not None:
        result = await session.execute(
            select(RatingModel.value).where(
                RatingModel.poetry_id == poetry_id,
                RatingModel.user_id == user_id,
            )
        )
        user_rating = result.scalar_one_or_none() or 0

    return {
        "score": int(score),
        "count": int(count),
        "user_rating": int(user_rating),
    }


async def set_rating(session, poetry_id: int, user_id: int, value: int) -> dict | None:
    poem = await session.get(PoetryModel, poetry_id)
    if poem is None:
        return None

    result = await session.execute(
        select(RatingModel).where(
            RatingModel.poetry_id == poetry_id,
            RatingModel.user_id == user_id,
        )
    )
    rating = result.scalar_one_or_none()

    if rating is None:
        rating = RatingModel(poetry_id=poetry_id, user_id=user_id, value=value)
        session.add(rating)
    else:
        rating.value = value

    await session.commit()

    return await get_rating(session=session, poetry_id=poetry_id, user_id=user_id)


async def remove_rating(session, poetry_id: int, user_id: int) -> dict | None:
    poem = await session.get(PoetryModel, poetry_id)
    if poem is None:
        return None

    result = await session.execute(
        select(RatingModel).where(
            RatingModel.poetry_id == poetry_id,
            RatingModel.user_id == user_id,
        )
    )
    rating = result.scalar_one_or_none()

    if rating is not None:
        await session.delete(rating)
        await session.commit()

    return await get_rating(session=session, poetry_id=poetry_id, user_id=user_id)


#crud functions
async def create(session, schema):
    return await poetry.create(session=session, obj_in=schema)


async def get_all_id(session):
    return await poetry.get_all(session=session)


async def get_by_id(session, id):
    return await poetry.get_by_id(session=session, id=id, name=None)


async def update(session, id, obj):
    return await poetry.update(session=session, id=id, obj_in=obj)


async def delete(session, id):
    return await poetry.delete(session=session, id=id)
