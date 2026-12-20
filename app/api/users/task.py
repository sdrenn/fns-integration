import asyncio
from asyncio import sleep
from os import stat
from time import sleep
from typing import NamedTuple

import httpx
import loguru
from fastapi import status
from loguru import logger

from app.db.models import Direction
from app.db.repository import AuditRepository, UserRepository
from app.soap import request_builder, request_queue, response_parser

from .models import BindRequestInn, BindRequestPhone, SoapArgs

audit = AuditRepository()
users = UserRepository()


def log_callback_creator(**kwargs):
    async def lcb(error_text):
        await audit.log(error_text=error_text, **kwargs)

    return lcb


async def round(soap_args: SoapArgs, user_id: int) -> dict | None:
    q = request_builder.build_send_msg(soap_args.method, soap_args.params)
    await audit.log(
        direction=Direction.OUTGOING,
        method_name=soap_args.method,
        payload=q,
        related_user_id=user_id,
    )
    r = await request_queue.req(
        q,
        log_callback_creator(
            direction=Direction.OUTGOING,
            method_name=soap_args.method,
            payload=q,
            related_user_id=user_id,
        ),
    )
    await audit.log(
        direction=Direction.INCOMING,
        method_name=soap_args.method,
        payload=r.text,
        http_status=r.status_code,
        related_user_id=user_id,
    )
    resp = response_parser.parse_req(r.text)

    if "MessageId" not in resp:
        await audit.log(
            direction=Direction.INCOMING,
            method_name=soap_args.method,
            payload=r.text,
            http_status=r.status_code,
            soap_status="UNPARSABLE_RESPONSE",
            related_user_id=user_id,
            error_text="Неудалось разобрать ответ SOAP сервиса",
        )
        return
    message_id = resp["MessageId"]

    q = request_builder.build_get_msg({"MessageId": message_id})
    while True:
        await audit.log(
            direction=Direction.OUTGOING,
            method_name=soap_args.method,
            payload=q,
            related_user_id=user_id,
            related_message_id=message_id,
        )
        r = await request_queue.req(
            q,
            log_callback=log_callback_creator(
                direction=Direction.OUTGOING,
                method_name=soap_args.method,
                payload=q,
                related_user_id=user_id,
            ),
            response_id=message_id,
        )

        status, resp = response_parser.parse_resp(r.text)
        if status == "COMPLETED":
            message = resp["Message"]
            if soap_args.method_resp in message:
                await audit.log(
                    direction=Direction.INCOMING,
                    method_name=soap_args.method,
                    payload=r.text,
                    http_status=r.status_code,
                    soap_status=status,
                    related_user_id=user_id,
                    related_message_id=message_id,
                )
                return message[soap_args.method_resp]
            elif "SmzPlatformError" in message:
                spe = message["SmzPlatformError"]
                if "Code" in spe and "Message" in spe:
                    msg = spe["Message"]
                    code = spe["Code"]
                    await audit.log(
                        direction=Direction.INCOMING,
                        method_name=soap_args.method,
                        payload=r.text,
                        http_status=r.status_code,
                        soap_status=status + "/" + code,
                        related_user_id=user_id,
                        related_message_id=message_id,
                        error_text=msg,
                    )
                else:
                    await audit.log(
                        direction=Direction.INCOMING,
                        method_name=soap_args.method,
                        payload=r.text,
                        http_status=r.status_code,
                        soap_status=status + "/UNPARSABLE_RESPONSE",
                        related_user_id=user_id,
                        related_message_id=message_id,
                        error_text="Неудалось разобрать ответ SOAP сервиса",
                    )
                return
            else:
                await audit.log(
                    direction=Direction.INCOMING,
                    method_name=soap_args.method,
                    payload=r.text,
                    http_status=r.status_code,
                    soap_status=status + "/UNPARSABLE_RESPONSE",
                    related_user_id=user_id,
                    related_message_id=message_id,
                    error_text="Неудалось разобрать ответ SOAP сервиса",
                )
                return
        else:
            await audit.log(
                direction=Direction.INCOMING,
                method_name=soap_args.method,
                payload=r.text,
                http_status=r.status_code,
                soap_status=status,
                related_user_id=user_id,
                related_message_id=message_id,
            )


async def bind_task(user_id: int, req: BindRequestPhone | BindRequestInn):
    msg = req.to_soap_tuple()
    message = await round(msg, user_id)
    if message is None or "Id" not in message:
        await users.update(
            user_id=user_id,
            status="FAILED",
        )
        return

    message_id = message["Id"]

    msg = SoapArgs(
        "GetBindPartnerStatusRequest",
        "GetBindPartnerStatusResponse",
        {"Id": message_id},
    )

    # TODO: Можно проверять количесво ретраев
    while True:
        message = await round(msg, user_id)
        if message is None or "Result" not in message or "Inn" not in message:
            await users.update(
                user_id=user_id,
                status="FAILED",
            )
            return

        result = message["Result"]
        if result == "IN_PROGRESS":
            # не чаще 5 раз в час по одной активной заявке (распределяем равномерно)
            await asyncio.sleep(12 * 60)
        elif result == "COMPLETED":
            await users.update(
                user_id=user_id,
                status=result,
                inn=message["Inn"],
                confirmed_permissions=[p.value for p in req.permissions],
            )
            return
        else:
            await users.update(
                user_id=user_id,
                status=result,
            )
            return
