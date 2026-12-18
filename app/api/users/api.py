from fastapi import APIRouter, BackgroundTasks

from .models import BindRequest
from .task import bind_task

router = APIRouter(prefix="/users")


@router.post("/bind")
async def bind_url(req: BindRequest, tasks: BackgroundTasks):
    tasks.add_task(bind_task)
    print(req.inn)
    return {"msg": "task created"}


@router.get("/{inn}")
async def get_user_url(inn: str):
    print(inn)
