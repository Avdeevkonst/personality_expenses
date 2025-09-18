from typing import Annotated

from fastapi import APIRouter, Depends

from src.common.schemas import (
    CategoryReturn,
    CreateOrUpdateCategory,
    CreateOrUpdateExpenses,
    ExpensesReturn,
    GetCategory,
    PersonalizeSummary,
)
from src.models import Category, Expenses
from src.services import CategoryServices, ExpensesServices

router = APIRouter()


@router.post(
    "/category/create",
    tags=["Category"],
    status_code=201,
    response_model=CategoryReturn,
)
async def create_category(payload: CreateOrUpdateCategory) -> Category:
    return await CategoryServices(uow=None).create(payload=payload)


@router.put(
    "/category/update",
    tags=["Category"],
    status_code=200,
    response_model=CategoryReturn,
)
async def update_category(
    payload: CreateOrUpdateCategory,
    conditions: Annotated[GetCategory, Depends(GetCategory)],
) -> Category:
    return await CategoryServices(uow=None).update(payload=payload, conditions=conditions)


@router.get(
    "/category",
    tags=["Category"],
    status_code=200,
    response_model=CategoryReturn,
)
async def get_category(conditions: Annotated[GetCategory, Depends(GetCategory)]) -> Category:
    return await CategoryServices(uow=None).get(conditions=conditions)


@router.get(
    "/category/all",
    tags=["Category"],
    status_code=200,
    response_model=list[CategoryReturn],
)
async def get_all_category() -> list[Category]:
    return await CategoryServices(uow=None).get_all()


@router.delete(
    "/category/delete",
    tags=["Category"],
    status_code=204,
)
async def delete_category(conditions: Annotated[GetCategory, Depends(GetCategory)]) -> None:
    return await CategoryServices(uow=None).delete(conditions=conditions)


@router.post(
    "/create",
    tags=["Expenses"],
    status_code=201,
    response_model=ExpensesReturn,
)
async def create_expenses(payload: CreateOrUpdateExpenses) -> Expenses:
    return await ExpensesServices(uow=None).create(payload=payload)


@router.get(
    "/analyze/{month}",
    tags=["Expenses"],
    status_code=200,
    response_model=PersonalizeSummary,
)
async def get_expenses_by_month(month: int):
    return await ExpensesServices(uow=None).analyze_by_month(month=month)


@router.get(
    "/analyze/{month}/{name}",
    tags=["Expenses"],
    status_code=200,
)
async def get_sum__expenses_by_name(month: int, name: str):
    return await ExpensesServices(uow=None).sum_by_name(name, month)
