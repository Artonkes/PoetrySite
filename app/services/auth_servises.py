from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.config import ALGORITHM, KEY_EXPIRE_MINUTES, SECRET_KEY
from app.database import SessionDepend
from app.models import UsersModel

password_hasher = PasswordHash(
    hashers=[
        Argon2Hasher(),
    ]
)


def veryfication_password(plain_password: str, hashed_password: str) -> bool:
    return password_hasher.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return password_hasher.hash(password)

#JWT
_CREDENTIALS_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)

def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    now = datetime.now()
    expire = now + (expires_delta or timedelta(minutes=KEY_EXPIRE_MINUTES))
    
    to_encode.update({
        "iat": int(now.timestamp()), 
        "exp": int(expire.timestamp()),
    })
    
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def veryfication_access_toke(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except ExpiredSignatureError:
        raise _CREDENTIALS_EXC
    except InvalidTokenError:
        raise _CREDENTIALS_EXC


def get_current_user_for_token(token: str):
    payload = veryfication_access_toke(token)
    sub = payload.get("sub")
    if sub is None:
        raise _CREDENTIALS_EXC
    try:
        return int(sub)
    except (TypeError, ValueError):
        raise _CREDENTIALS_EXC


bearer_scheme = HTTPBearer()
bearer_scheme_optional = HTTPBearer(auto_error=False)

async def get_current_user(
    token_data: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    session: SessionDepend
) -> UsersModel:
    user_id = get_current_user_for_token(token_data.credentials) 
    
    user = await session.get(UsersModel, user_id)
    if user is None:
        raise _CREDENTIALS_EXC
    return user

CurrentUser = Annotated[UsersModel, Depends(get_current_user)]


async def get_current_user_optional(
    token_data: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme_optional)],
    session: SessionDepend,
) -> UsersModel | None:
    if token_data is None:
        return None

    try:
        user_id = get_current_user_for_token(token_data.credentials)
    except HTTPException:
        return None

    return await session.get(UsersModel, user_id)

OptionalCurrentUser = Annotated[UsersModel | None, Depends(get_current_user_optional)]