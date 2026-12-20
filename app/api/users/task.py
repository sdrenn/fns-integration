from asyncio import sleep
from os import stat
from time import sleep

import httpx
import loguru
from loguru import logger

from app.soap import request_builder, request_queue, response_parser

from .models import BindRequestInn, BindRequestPhone


async def round(msg_send):
    msg_type, msg_resp_type, msg_params = msg_send
    q = request_builder.build_send_msg(msg_type, msg_params)
    r = await request_queue.req(q)
    resp = response_parser.parse_req(r.text)
    print(resp)

    if "MessageId" not in resp:
        return
    message_id = resp["MessageId"]
    print(message_id)

    q = request_builder.build_get_msg({"MessageId": message_id})
    while True:
        r = await request_queue.req(q, response_id=message_id)
        status, resp = response_parser.parse_resp(r.text)
        print(resp)
        if status == "COMPLETED":
            message = resp["Message"]
            if msg_resp_type in message:
                return message[msg_resp_type]
            elif "Code" in message and "Message" in message:
                msg = message["Message"]
                code = message["Code"]
                logger.error(f"{code}: {msg}")
                return


async def bind_task(req: BindRequestPhone | BindRequestInn):
    msg = req.to_soap_tuple()
    print(msg)
    message = await round(msg)
    if message is None:
        return

    message_id = message["Id"]

    print("new round")
    msg = (
        "GetBindPartnerStatusRequest",
        "GetBindPartnerStatusResponse",
        {"Id": message_id},
    )
    message = await round(msg)
    if message is None:
        return
    print(message["Result"])
