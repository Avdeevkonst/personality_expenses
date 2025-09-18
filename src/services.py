from sqlalchemy import func, select

from src.common.db import CrudEntity, PgUnitOfWork
from src.common.schemas import CreateOrUpdateCategory, CreateOrUpdateExpenses, GetCategory, GetExpenses
from src.models import Category, Expenses


class CategoryServices:
    def __init__(self, uow: PgUnitOfWork | None) -> None:
        self.uow = uow or PgUnitOfWork()
        self.__model = Category
        self._crud: CrudEntity[Category] = CrudEntity[Category](model=Category, uow=self.uow)

    async def create(self, payload: CreateOrUpdateCategory) -> Category:
        async with self.uow:
            return await self._crud.create_entity(payload=payload)

    async def update(self, payload: CreateOrUpdateCategory, conditions: GetCategory) -> Category:
        async with self.uow:
            return await self._crud.update_entity(payload=payload, conditions=conditions)

    async def get(self, conditions: GetCategory) -> Category:
        async with self.uow:
            return await self._crud.get_entity_by_conditions(conditions=conditions)

    async def get_all(self) -> list[Category]:
        async with self.uow:
            return await self._crud.get_all()

    async def delete(self, conditions: GetCategory) -> None:
        async with self.uow:
            return await self._crud.delete_entity(conditions=conditions)


class ExpensesServices:
    def __init__(self, uow: PgUnitOfWork | None) -> None:
        self.uow = uow or PgUnitOfWork()
        self.__model = Expenses
        self._crud = CrudEntity[Expenses](model=Expenses, uow=self.uow)

    async def create(self, payload: CreateOrUpdateExpenses) -> Expenses:
        async with self.uow:
            return await self._crud.create_entity(payload=payload)

    async def get(self, conditions: GetExpenses) -> list[Expenses]: ...

    async def analyze_by_month(self, month: int):  # x-process-time: 0.04521512985229492
        # Вложенная агрегация в JSON: { comment: { category_name: total_amount } }
        base_agg = (
            select(
                Expenses.comment.label("comment"),
                Category.name.label("category_name"),
                func.sum(Expenses.amount).label("total_amount"),
            )
            .select_from(Expenses)
            .join(Category, Expenses.category_id == Category.id)
            .where(self.__model.month == month)
            .group_by(self.__model.comment, Category.name)
        ).subquery()

        per_comment = (
            select(
                base_agg.c.comment,
                func.jsonb_object_agg(base_agg.c.category_name, base_agg.c.total_amount).label("categories"),
                func.sum(base_agg.c.total_amount).label("total_sum"),
            )
            .select_from(base_agg)
            .group_by(base_agg.c.comment)
        ).subquery()

        query = select(
            func.jsonb_object_agg(
                per_comment.c.comment,
                func.jsonb_build_object(
                    "categories",
                    per_comment.c.categories,
                    "total_sum",
                    per_comment.c.total_sum,
                ),
            ).label("result")
        )

        async with self.uow:
            res = await self.uow.execute(query)
            payload = res.scalar_one_or_none()
        return payload or {}

    async def sum_by_name(self, name: str, month: int) -> int:
        query = select(func.sum(self.__model.amount)).where(
            self.__model.comment == name,
            self.__model.month == month,
        )
        async with self.uow:
            res = await self.uow.execute(query)
            payload = res.scalar_one_or_none()
        return payload or 0
