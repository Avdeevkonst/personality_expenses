from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ReturnBase(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class Category(BaseModel):
    name: str
    comment: str | None = None


class CreateOrUpdateCategory(Category): ...


class GetCategory(BaseModel):
    name: str | None = None
    id: UUID | None = None


class CategoryReturn(ReturnBase, Category): ...


class Expenses(BaseModel):
    amount: float
    comment: str
    month: int
    category_id: UUID


class GetExpenses(BaseModel):
    amount: float | None = None
    amount_ge: float | None = None
    amount_le: float | None = None
    month: int | None = None
    id: UUID | None = None
    category_id: UUID | None = None


class CreateOrUpdateExpenses(Expenses): ...


class ExpensesReturn(ReturnBase, Expenses): ...


class Summary(BaseModel):
    category_name: str
    comment: str
    total_amount: float


class PersonalizeSummary(BaseModel):
    Ася: dict[str, float]
    Костя: dict[str, float]
