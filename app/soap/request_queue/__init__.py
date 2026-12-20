import asyncio
import os
from datetime import datetime, timedelta
from typing import Callable
from uuid import uuid4

import httpx
from loguru import logger

from app.db.repository import AuditRepository

audit = AuditRepository()


class RequestQueue:
    def __init__(self) -> None:
        self.queue = asyncio.Queue()
        self.done = {}
        self.run = False
        self.queue_task = None
        self.url = os.environ["SOAP_URL"] + "/soap"

    def run_loop(self):
        self.queue_task = asyncio.create_task(self.loop())

    async def loop(self):
        while True:
            req_id, data, log_callback, response_id = await self.queue.get()
            try:
                res = await self._req(data)
                self.done[req_id] = res
            except Exception as ex:
                logger.error(ex)
                await log_callback(ex.args[0])
                await self.queue.put((req_id, data, log_callback, response_id))

            await asyncio.sleep(5)

    async def start(self):
        if not self.queue_task:
            self.run_loop()

    async def stop(self):
        if self.queue_task:
            self.queue_task.cancel()

    async def req(
        self, data, log_callback: Callable, response_id: str | None = None
    ) -> httpx.Response:
        req_id = uuid4()
        await self.queue.put((req_id, data, log_callback, response_id))

        while req_id not in self.done:
            await asyncio.sleep(1)
        res = self.done.pop(req_id)
        return res

    async def _req(self, data) -> httpx.Response:
        headers = {"Content-Type": "application/xml"}
        async with httpx.AsyncClient() as client:
            r = await client.post(self.url, data=data, headers=headers)
        return r
