import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

import aiosqlite

_SCHEMA_PATH = Path(__file__).parent / "schema.sql"


class Database:
    def __init__(self):
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self.path = os.environ["DATABASE_PATH"]
        self._conn = await aiosqlite.connect(self.path)
        assert self.conn is not None
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON")
        await self._conn.executescript(_SCHEMA_PATH.read_text(encoding="utf-8"))
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("DB is not connected")
        return self._conn

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[aiosqlite.Connection]:
        conn = self.conn
        try:
            yield conn
            await conn.commit()
        except Exception:
            await conn.rollback()
            raise


db = Database()


async def init_db() -> None:
    print("AAAAAA")
    await db.connect()


async def close_db() -> None:
    await db.close()
