from uuid import UUID

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.common.models import Comment, General


class Category(General, Comment):
    name: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
    expenses: Mapped[list["Expenses"]] = relationship(back_populates="category")


class Expenses(General, Comment):
    amount: Mapped[float]
    month: Mapped[int]
    category_id: Mapped[UUID] = mapped_column(ForeignKey("category.id"))
    category: Mapped["Category"] = relationship(back_populates="expenses")
