from asyncio import sleep
from os import stat
from time import sleep

import httpx

from app.soap import request_builder, request_queue, response_parser

from .models import BindRequestInn, BindRequestPhone


async def round(msg_send):
    msg_type, msg_resp_type, msg_params = msg_send
    q = request_builder.build_send_msg(msg_type, msg_params)
    r = await request_queue.req(q)
    message_id = response_parser.parse_req(r.text)
    print(message_id)

    q = request_builder.build_get_msg({"MessageId": message_id})
    while True:
        r = await request_queue.req(q)
        status, resp = response_parser.parse_resp(r.text)
        print(resp)
        if status == "COMPLETED":
            message = resp["Message"][msg_resp_type]
            return message


async def bind_task(req: BindRequestPhone | BindRequestInn):
    msg = req.to_soap_tuple()
    print(msg)
    message = await round(msg)
    message_id = message["Id"]

    print("new round")
    msg = (
        "GetBindPartnerStatusRequest",
        "GetBindPartnerStatusResponse",
        {"Id": message_id},
    )
    message = await round(msg)
    print(message)
