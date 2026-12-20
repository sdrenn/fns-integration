from contextlib import asynccontextmanager

from dotenv import load_dotenv

from app.db.connection import close_db, init_db

load_dotenv()
import os

from fastapi import APIRouter, FastAPI

from app.soap import request_queue

from .api import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await request_queue.start()
    try:
        yield
    finally:
        await request_queue.stop()
        await close_db()


app = FastAPI(title="ФНС интеграция", lifespan=lifespan)
app.include_router(router)
