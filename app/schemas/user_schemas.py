import re
from typing import Annotated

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
    password: SecretStr = Field(min_length=1)

    @field_validator("password")
    @classmethod
    def validation_password(cls, value: SecretStr) -> SecretStr:
        password = value.get_secret_value()
        errors = []

        if len(password) < 6:
            errors.append("минимум 6 символов")
        if not re.search(r"[A-ZА-ЯЁ]", password):
            errors.append("заглавную букву")
        if not re.search(r"[a-zа-яё]", password):
            errors.append("строчную букву")
        if not re.search(r"\d", password):
            errors.append("цифру")
        if not re.search(r"[^a-zA-Zа-яА-ЯёЁ0-9\s]", password):
            errors.append("спецсимвол")

        if errors:
            raise ValueError("В пароле не хватает: " + ", ".join(errors))

        return value


class UserUpdate(BaseModel):
    name: Username | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str

#Schema to token for user
class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: str
