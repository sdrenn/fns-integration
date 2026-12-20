import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from loguru import logger

load_dotenv()
print("AAA", os.environ["DATABASE_PATH"])
import os

from fastapi import APIRouter, FastAPI

from app.db.connection import close_db, init_db
from app.soap import request_queue

from .api import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Запуск приложения")
    await init_db()
    await request_queue.start()
    try:
        yield
    finally:
        await request_queue.stop()
        await close_db()
        logger.info("Приложение остановлено")


app = FastAPI(title="ФНС интеграция", lifespan=lifespan)
app.include_router(router)
