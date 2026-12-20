from fastapi import APIRouter, BackgroundTasks, HTTPException
from loguru import logger

from app.db.repository import UserRepository

from .models import BindRequestInn, BindRequestPhone
from .task import bind_task

router = APIRouter(prefix="/users")

users = UserRepository()


@router.post("/bind")
async def bind_url(req: BindRequestPhone | BindRequestInn, tasks: BackgroundTasks):
    logger.info("POST /api/users/bind: fio={}", req.fio)
    user = await users.create(
        fio=req.fio,
        phone=getattr(req, "phone", None),
        permissions=[p.value for p in req.permissions],
        inn=getattr(req, "inn", None),
    )
    tasks.add_task(bind_task, user.id, req)
    logger.info("Пользователь создан, user_id={}, задача поставлена", user.id)
    return {"msg": "task created"}


@router.get("/{inn}")
async def get_user_url(inn: str):
    user = await users.get_by_inn(inn)
    if user is None:
        raise HTTPException(status_code=404, detail="user not found")
    return user
