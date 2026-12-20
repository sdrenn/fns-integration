from enum import StrEnum
from typing import Any, NamedTuple

from pydantic import BaseModel, Field


class SoapArgs(NamedTuple):
    method: str
    method_resp: str
    params: dict[str, Any]


class Permission(StrEnum):
    PAYMENT_INFORMATION = "PAYMENT_INFORMATION"
    TAX_PAYMENT = "TAX_PAYMENT"
    INCOME_LIST = "INCOME_LIST"
    INCOME_SUMMARY = "INCOME_SUMMARY"
    CANCEL_INCOME = "CANCEL_INCOME"
    CANCEL_ANY_INCOME = "CANCEL_ANY_INCOME"
    TAXPAYER_UPDATE = "TAXPAYER_UPDATE"
    PERMISSIONS_MGMT = "PERMISSIONS_MGMT"
    INCOME_REGISTRATION = "INCOME_REGISTRATION"


class BindRequestPhone(BaseModel):
    fio: str
    phone: str = Field(pattern=r"^\+[1-9]\d{1,14}$")
    permissions: list[Permission]

    def to_soap_tuple(self) -> SoapArgs:
        return SoapArgs(
            "PostBindPartnerWithPhoneRequest",
            "PostBindPartnerWithPhoneResponse",
            {"Phone": self.phone, "Permissions": self.permissions},
        )


class BindRequestInn(BaseModel):
    fio: str
    inn: str
    permissions: list[Permission]

    def to_soap_tuple(self) -> SoapArgs:
        return SoapArgs(
            "PostBindPartnerWithInnRequest",
            "PostBindPartnerWithInnResponse",
            {"Inn": self.inn, "Permissions": self.permissions},
        )
