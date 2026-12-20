from typing import Iterable

from .templates import GET_MESSAGE_REQUEST_TEMPLATE, SEND_MESSAGE_REQUEST_TEMPLATE


class SoapRequestBuilder:
    """Сборка SOAP-конвертов для эмулятора ФНС.

    Поддерживаются два вида запросов:
      * SendMessageRequest — обёртка для бизнес-методов
        (PostBindPartnerWithPhoneRequest, PostBindPartnerWithInnRequest,
        GetBindPartnerStatusRequest и т.п.);
      * GetMessageRequest — получение результата обработки сообщения
        по MessageId.
    """

    def _join(self, string: str) -> str:
        return "".join(string.strip("\n").split("\n"))

    def build_send_msg(self, msg_type, msg_params):
        """Собрать SendMessageRequest с телом `<f:{msg_type}>...</f:{msg_type}>`.

        Списки разворачиваются в повторяющиеся элементы (например,
        несколько `<f:Permissions>`).
        """
        arg_tuples = []
        for name, value in msg_params.items():
            if isinstance(value, list):
                arg_tuples.extend([(name, v) for v in value])
            else:
                arg_tuples.append((name, value))

        args = [f"<f:{name}>{value}</f:{name}>" for name, value in arg_tuples]
        body = "".join([f"<f:{msg_type}>", *args, f"</f:{msg_type}>"])

        return self._join(SEND_MESSAGE_REQUEST_TEMPLATE.format(body=body))

    def build_get_msg(self, msg_params):
        """Собрать GetMessageRequest (получение результата по MessageId)."""
        args = [f"<a:{name}>{value}</a:{name}>" for name, value in msg_params.items()]
        body = "".join(*args)

        return self._join(GET_MESSAGE_REQUEST_TEMPLATE.format(body=body))
