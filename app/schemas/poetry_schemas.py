from typing import Literal, Optional

from pydantic import BaseModel, Field


class PoetrySchema(BaseModel):
    name: str = Field()
    text: str = Field()
    genre: str = Field()

class PoetryUpdate(BaseModel):
    name: Optional[str] = Field(default=None)
    text: Optional[str] = Field(default=None)


class RatingSchema(BaseModel):
    value: Literal[-1, 1] = Field(description="1 — нравится, -1 — не нравится")


class RatingRead(BaseModel):
    score: int
    count: int
    user_rating: int
