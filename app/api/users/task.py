from asyncio import sleep


async def bind_task():
    await sleep(5)
    print("task done")
