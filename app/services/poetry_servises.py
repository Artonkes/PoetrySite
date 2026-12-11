from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.crud import CRUDBase
from app.models import PoetryModel, UsersModel

poetry = CRUDBase(model=PoetryModel)


async def searches_poetry(session, name_poetry):
    result = await session.execute(
        select(PoetryModel)
        .options(selectinload(PoetryModel.author))
        .where(PoetryModel.name == name_poetry)
    )
    
    poems = result.scalars().all()

    if not poems:
        return None

    form_return = [
        {
            "id": poem.id,
            "name": poem.name,
            "text": poem.text,
            "genre": poem.genre,
            "create_at": poem.create_at,
            "author_id": poem.author_id,
            "author_name": poem.author.name,
        }
        for poem in poems
    ]

    return form_return


async def poetry_feed(session):
    result = await session.execute(
        select(PoetryModel)
        .options(selectinload(PoetryModel.author))
    )

    poems = result.scalars().all()

    form_return = [
        {
            "id": poem.id,
            "name": poem.name,
            "text": poem.text,
            "genre": poem.genre,
            "create_at": poem.create_at,
            "author_id": poem.author_id,
            "author_name": poem.author.name,
        }
        for poem in poems
    ]

    return form_return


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