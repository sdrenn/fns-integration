import asyncio
from unittest.mock import AsyncMock

import pytest

from app.soap.request_queue import RequestQueue


@pytest.mark.asyncio
async def test_queue_rate_limit(monkeypatch):
    q = RequestQueue()
    sent = []

    async def fake_req(data):
        sent.append(data)
        return AsyncMock(status_code=200, text="ok")

    monkeypatch.setattr(q, "_req", fake_req)
    q.run_loop()
    try:
        cb = AsyncMock()
        await q.req("<xml/>", cb)
        assert len(sent) == 1
    finally:
        await q.stop()
