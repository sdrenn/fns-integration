from pydantic import BaseModel


class BindRequest(BaseModel):
    fio: str
    inn: str
    phone: str
    permissions: list[str]
