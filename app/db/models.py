import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


class UserStatus(StrEnum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Direction(StrEnum):
    OUTGOING = "OUTGOING"
    INCOMING = "INCOMING"


@dataclass(slots=True)
class User:
    id: int
    fio: str
    inn: str | None
    phone: str | None
    status: UserStatus
    permissions: list[str] = field(default_factory=list)
    confirmed_permissions: list[str] = field(default_factory=list)
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_row(cls, row) -> "User":
        return cls(
            id=row["id"],
            fio=row["fio"],
            inn=row["inn"],
            phone=row["phone"],
            status=UserStatus(row["status"]),
            permissions=json.loads(row["permissions"] or "[]"),
            confirmed_permissions=json.loads(row["confirmed_permissions"] or "[]"),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )


@dataclass(slots=True)
class AuditEntry:
    id: int
    created_at: str
    direction: Direction
    method_name: str
    payload: str
    related_user_id: int | None
    related_message_id: str | None
    http_status: int | None
    soap_status: str | None
    error_text: str | None

    @classmethod
    def from_row(cls, row) -> "AuditEntry":
        return cls(
            id=row["id"],
            created_at=row["created_at"],
            direction=Direction(row["direction"]),
            method_name=row["method_name"],
            payload=row["payload"],
            related_user_id=row["related_user_id"],
            related_message_id=row["related_message_id"],
            http_status=row["http_status"],
            soap_status=row["soap_status"],
            error_text=row["error_text"],
        )
