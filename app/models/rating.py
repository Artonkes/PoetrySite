from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class RatingModel(Base):
    __tablename__ = "poetry_ratings"
    __table_args__ = (
        UniqueConstraint("poetry_id", "user_id", name="uq_poetry_rating_user"),
        CheckConstraint("value IN (-1, 1)", name="ck_poetry_rating_value"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    value: Mapped[int] = mapped_column(Integer, nullable=False)
    create_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    update_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), default=func.now())

    poetry_id: Mapped[int] = mapped_column(
        ForeignKey("poetry.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    poetry: Mapped["PoetryModel"] = relationship("PoetryModel", back_populates="ratings")
    user: Mapped["UsersModel"] = relationship("UsersModel", back_populates="ratings")

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.poetry_id}: {self.value}"
