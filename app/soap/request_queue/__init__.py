import asyncio
import os

import httpx


class RequestQueue:
    def __init__(self) -> None:
        self.queue = asyncio.Queue()
        self.done = {}
        self.run = False

    def run_loop(self):
        asyncio.create_task(self.loop())
        self.run = True

    async def loop(self):
        while True:
            req_id, data = await self.queue.get()
            res = await self._req(data)
            self.done[req_id] = res
            await asyncio.sleep(5)

    async def req(self, data):
        if not self.run:
            self.run_loop()
        req_id = id(data)
        await self.queue.put((req_id, data))
        while req_id not in self.done:
            await asyncio.sleep(1)
        res = self.done.pop(req_id)
        return res

    async def _req(self, data):
        url = os.environ["SOAP_URL"] + "/soap"
        headers = {"Content-Type": "application/xml"}
        async with httpx.AsyncClient() as client:
            r = await client.post(url, data=data, headers=headers)
        return r
