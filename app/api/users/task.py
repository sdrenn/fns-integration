from asyncio import sleep


async def bind_task():
    await sleep(1)
    print("task done")
