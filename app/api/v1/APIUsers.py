from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database import SessionDepend
from app.schemas import UserCreate, UserRead, UserUpdate
from app.services.auth_servises import get_current_user_for_token
from app.services.users_servises import (
    authorization,
    create,
    delete,
    get_all_id,
    get_by_id,
    update,
)

router = APIRouter(
    prefix="/api/users/v1",
    tags=["Users"]
)

security = HTTPBearer()


async def get_current_user(credentails: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentails.credentials
    return get_current_user_for_token(token)


@router.post("/registration/", status_code=status.HTTP_201_CREATED, response_model=UserRead, summary="Create user")
async def registration(user: UserCreate, session: SessionDepend):
    return await create(session=session, schema=user)


@router.post("/authorization", status_code=status.HTTP_200_OK)
async def authorization_user(user: UserCreate, session: SessionDepend):
    return await authorization(session=session, schema=user)


@router.get("/me/")
async def get_me(current_user: str = Depends(get_current_user)):
    return {"username": current_user}


@router.get("/profile/")
async def get_profile(session: SessionDepend, current_user: str = Depends(get_current_user)):
    return {"username": current_user}


@router.put("/update/{user_id}/", status_code=status.HTTP_200_OK, response_model=UserRead, summary="Update user")
async def update_user(session: SessionDepend, user_id: int, user_update: UserUpdate):
    user = await update(session=session, id=user_id, obj=user_update.model_dump())
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User is not found")
    return user


#ADMIN CONTROI
@router.get("/get/{user_id}/", status_code=status.HTTP_200_OK, response_model=UserRead, summary="Get user by id")
async def get_user_by_id(user_id: int, session: SessionDepend):
    user = await get_by_id(session=session, id=user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User is not found")
    return user
    


@router.get("/get_all_users/", status_code=status.HTTP_200_OK, response_model=list[UserRead], summary="Get all users")
async def get_all(session: SessionDepend):
    return await get_all_id(session=session)


@router.delete("/delete/{user_id}/", status_code=status.HTTP_200_OK, summary="Delet user")
async def delete_user(user_id: int, session: SessionDepend):
    await delete(session=session, id=user_id)
    return {"detail": "User deleted"}