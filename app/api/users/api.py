from fastapi import APIRouter, BackgroundTasks

from app.db.repository import UserRepository

from .models import BindRequestInn, BindRequestPhone
from .task import bind_task

router = APIRouter(prefix="/users")

users = UserRepository()


@router.post("/bind")
async def bind_url(req: BindRequestPhone | BindRequestInn, tasks: BackgroundTasks):
    user = await users.create(
        fio=req.fio,
        phone=getattr(req, "phone", None),
        permissions=[p.value for p in req.permissions],
        inn=getattr(req, "inn", None),
    )
    tasks.add_task(bind_task, user.id, req)
    return {"msg": "task created"}


@router.get("/{inn}")
async def get_user_url(inn: str):
    user = await users.get_by_inn(inn)
    return user
