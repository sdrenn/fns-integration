from fastapi import APIRouter

from .models import BindRequest

router = APIRouter(prefix="/users")


@router.post("/bind")
async def bind_url(req: BindRequest):
    print(req.inn)


@router.get("/{inn}")
async def get_user_url(inn: str):
    print(inn)
