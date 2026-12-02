from typing import Optional

from pydantic import BaseModel, Field


class PoetrySchema(BaseModel):
    name: str = Field()
    text: str = Field()
    author_id: int = Field()

class PoetryUpdate(BaseModel):
    name: Optional[str] = Field(default=None)
    text: Optional[str] = Field(default=None)