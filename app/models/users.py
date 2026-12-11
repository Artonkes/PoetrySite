from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class UsersModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    create_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    update_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), default=func.now())

    poetry: Mapped[list["PoetryModel"]] = relationship(
        "PoetryModel",
        back_populates="author",
        cascade="all, delete-orphan",
    )
    ratings: Mapped[list["RatingModel"]] = relationship(
        "RatingModel",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __str__(self) -> str:
        return self.name