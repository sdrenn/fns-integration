from fastapi import APIRouter, BackgroundTasks

from .models import BindRequestInn, BindRequestPhone
from .task import bind_task

router = APIRouter(prefix="/users")


@router.post("/bind")
async def bind_url(req: BindRequestPhone | BindRequestInn, tasks: BackgroundTasks):
    tasks.add_task(bind_task, req)
    return {"msg": "task created"}


@router.get("/{inn}")
async def get_user_url(inn: str):
    print(inn)
