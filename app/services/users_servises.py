from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.schemas import TokenSchema
from app.crud import CRUDBase
from app.models.users import UsersModel
from app.services.auth_servises import (
    create_access_token,
    get_password_hash,
    veryfication_password,
)

user = CRUDBase(model=UsersModel)


async def get_all_id(session):
    return await user.get_all(session=session)


async def get_by_id(session, id):
    return await user.get_by_id(session=session, id=id, name=None)


async def create(session, schema):
    try:
        hash_password = get_password_hash(schema.password.get_secret_value())

        user_data = {
            "name": schema.name,
            "password": hash_password
        }

        return await user.create(session=session, obj_in=user_data)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=400, detail="User is found")


async def authorization(session, schema) -> TokenSchema:
    query = await session.execute(
        select(UsersModel).where(UsersModel.name == schema.name)
    )
    user_data = query.scalar_one_or_none()

    if user_data is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not found")

    if not veryfication_password(schema.password.get_secret_value(), user_data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invilid password")

    access_token = create_access_token(data={"sub": str(user_data.id)})

    return TokenSchema(
        access_token=access_token,
        user_id=user_data.id,
        name=user_data.name,
    )
    

async def update(session, id, obj):
    try:
        if 'password' in obj and obj['password']:
            obj['password'] = get_password_hash(obj['password'])

        return await user.update(session=session, id=id, obj_in=obj)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=400, detail="User is found")


async def delete(session, id):
    return await user.delete(session=session, id=id)
    