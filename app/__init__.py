from dotenv import load_dotenv
from fastapi import APIRouter, FastAPI

from .api import router

load_dotenv()
app = FastAPI(title="ФНС интеграция")
app.include_router(router)
