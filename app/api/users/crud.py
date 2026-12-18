from fastapi import APIRouter

router = APIRouter(prefix="/users")


@router.post("/bind")
async def bind_url(fio: str, inn: str, phone: str, permissions: list[str]):
    print(inn)


@router.get("/{inn}")
async def get_user_url(inn: str):
    print(inn)
