from dotenv import load_dotenv

load_dotenv()
from fastapi import APIRouter, FastAPI

from .api import router

app = FastAPI(title="ФНС интеграция")
app.include_router(router)
