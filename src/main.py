import typing as tp
from time import time

from fastapi import APIRouter, FastAPI, Request, Response
from loguru import logger

from src.routers import router as general_router

app = FastAPI(title="expenses")

main_router = APIRouter(prefix="/expenses")

main_router.include_router(general_router)

app.include_router(main_router)


@app.middleware("http")
async def time_counter(request: Request, call_next: tp.Callable[[Request], tp.Awaitable[Response]]) -> Response:
    logger.info(f"Start process of request {request.url}")
    start = time()
    response: Response = await call_next(request)
    end = time() - start
    logger.info(f"Processing {request.url} compute for {end} seconds")
    response.headers["x-process-time"] = str(end)

    return response
