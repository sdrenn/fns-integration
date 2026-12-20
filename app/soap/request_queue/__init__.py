import asyncio
import os
from datetime import datetime, timedelta

import httpx
from loguru import logger


class RequestQueue:
    def __init__(self) -> None:
        self.queue = asyncio.Queue()
        self.done = {}
        self.run = False
        self.url = os.environ["SOAP_URL"] + "/soap"
        self.response_id_last_requested: dict[str, datetime] = {}

    def run_loop(self):
        asyncio.create_task(self.loop())
        self.run = True

    def response_timeout_waited(self, response_id: str) -> bool:
        if response_id not in self.response_id_last_requested:
            return True
        last_time = self.response_id_last_requested[response_id]
        return datetime.now() - last_time > timedelta(minutes=12)

    async def loop(self):
        while True:
            req_id, data, response_id = await self.queue.get()
            if not self.response_timeout_waited(response_id):
                if self.queue.empty():
                    await asyncio.sleep(1)
                await self.queue.put((req_id, data, response_id))
            try:
                res = await self._req(data)
                self.done[req_id] = res
            except Exception as ex:
                logger.error(ex)
                await self.queue.put((req_id, data, response_id))

            await asyncio.sleep(5)

    async def req(self, data, response_id=None):
        if not self.run:
            self.run_loop()
        req_id = id(data)
        await self.queue.put((req_id, data, response_id))
        while req_id not in self.done:
            await asyncio.sleep(1)
        res = self.done.pop(req_id)
        return res

    async def _req(self, data):
        headers = {"Content-Type": "application/xml"}
        async with httpx.AsyncClient() as client:
            r = await client.post(self.url, data=data, headers=headers)
        return r
