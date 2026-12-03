from typing import Annotated
import re
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
    field_validator,
)

Username = Annotated[str, StringConstraints(
    strip_whitespace=True,
    min_length=3,
    max_length=50,
    pattern=r"^[a-zA-Zа-яА-ЯёЁ0-9_-]+$",
)]


class UserBaseSchema(BaseModel):
    name: Username

    
class UserCreate(UserBaseSchema):
    password: SecretStr = Field(min_length=6)

    @field_validator("password")
    @classmethod
    def validation_password(cls, value: SecretStr) -> SecretStr:
        password = value.get_secret_value()

        if not re.search(r"[A-ZА-ЯЁ]", password):
            raise ValueError("Пароль должен содержать заглавную букву")

        if not re.search(r"[a-zа-яё]", password):
            raise ValueError("Пароль должен содержать строчную букву")

        if not re.search(r"\d", password):
            raise ValueError("Пароль должен содержать цифру")

        return value


class UserUpdate(BaseModel):
    name: Username | None = None
    roule: bool | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    roule: bool

#Schema to token for user
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenDate(BaseModel):
    username: str | None = None
