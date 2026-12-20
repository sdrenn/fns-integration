from __future__ import annotations

import json

import aiosqlite

from .connection import db
from .models import AuditEntry, Direction, User, UserStatus


# ---------- Users ----------
class UserRepository:
    def __init__(self, conn: aiosqlite.Connection | None = None):
        self._conn = conn

    @property
    def conn(self) -> aiosqlite.Connection:
        return self._conn or db.conn

    async def create(
        self,
        *,
        fio: str,
        phone: str | None,
        permissions: list[str],
        inn: str | None = None,
    ) -> User:
        sql = """
            INSERT INTO users (fio, inn, phone, permissions, status)
            VALUES (?, ?, ?, ?, ?)
            RETURNING *
        """
        cur = await self.conn.execute(
            sql,
            (
                fio,
                inn,
                phone,
                json.dumps(permissions, ensure_ascii=False),
                UserStatus.PENDING.value,
            ),
        )
        row = await cur.fetchone()
        await cur.close()
        await self.conn.commit()
        return User.from_row(row)

    async def get_by_inn(self, inn: str) -> User | None:
        cur = await self.conn.execute("SELECT * FROM users WHERE inn = ?", (inn,))
        row = await cur.fetchone()
        await cur.close()
        return User.from_row(row) if row else None

    async def get_by_id(self, user_id: int) -> User | None:
        cur = await self.conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = await cur.fetchone()
        await cur.close()
        return User.from_row(row) if row else None

    async def get_by_phone(self, phone: str) -> User | None:
        cur = await self.conn.execute(
            "SELECT * FROM users WHERE phone = ? ORDER BY id DESC LIMIT 1",
            (phone,),
        )
        row = await cur.fetchone()
        await cur.close()
        return User.from_row(row) if row else None

    async def update(self, user_id: int, **fields) -> User | None:
        if not fields:
            return await self.get_by_id(user_id)

        # JSON-поля сериализуем
        for key in ("permissions", "confirmed_permissions"):
            if key in fields and not isinstance(fields[key], str):
                fields[key] = json.dumps(fields[key], ensure_ascii=False)
        if "status" in fields and isinstance(fields["status"], UserStatus):
            fields["status"] = fields["status"].value

        cols = ", ".join(f"{k} = ?" for k in fields)
        vals = list(fields.values()) + [user_id]
        cur = await self.conn.execute(
            f"UPDATE users SET {cols}, updated_at = datetime('now') "
            f"WHERE id = ? RETURNING *",
            vals,
        )
        row = await cur.fetchone()
        await cur.close()
        await self.conn.commit()
        return User.from_row(row) if row else None

    async def set_status(
        self, user_id: int, status: UserStatus, **fields
    ) -> User | None:
        fields["status"] = status
        return await self.update(user_id, **fields)


# ---------- Audit ----------
class AuditRepository:
    def __init__(self, conn: aiosqlite.Connection | None = None):
        self._conn = conn

    @property
    def conn(self) -> aiosqlite.Connection:
        return self._conn or db.conn

    async def log(
        self,
        *,
        direction: Direction,
        method_name: str,
        payload: str,
        related_user_id: int | None = None,
        related_message_id: str | None = None,
        http_status: int | None = None,
        soap_status: str | None = None,
        error_text: str | None = None,
    ) -> AuditEntry:
        sql = """
            INSERT INTO audit_log
                (direction, method_name, payload, related_user_id,
                 related_message_id, http_status, soap_status, error_text)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            RETURNING *
        """
        cur = await self.conn.execute(
            sql,
            (
                direction.value if isinstance(direction, Direction) else direction,
                method_name,
                payload,
                related_user_id,
                related_message_id,
                http_status,
                soap_status,
                error_text,
            ),
        )
        row = await cur.fetchone()
        await cur.close()
        await self.conn.commit()
        return AuditEntry.from_row(row)

    async def history_for_user(self, user_id: int) -> list[AuditEntry]:
        cur = await self.conn.execute(
            "SELECT * FROM audit_log WHERE related_user_id = ? "
            "ORDER BY created_at, id",
            (user_id,),
        )
        rows = await cur.fetchall()
        await cur.close()
        return [AuditEntry.from_row(r) for r in rows]

    async def history_by_inn(self, inn: str) -> list[AuditEntry]:
        cur = await self.conn.execute(
            """
            SELECT a.* FROM audit_log a
            JOIN users u ON u.id = a.related_user_id
            WHERE u.inn = ?
            ORDER BY a.created_at, a.id
            """,
            (inn,),
        )
        rows = await cur.fetchall()
        await cur.close()
        return [AuditEntry.from_row(r) for r in rows]
