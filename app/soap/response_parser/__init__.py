import xmltodict


class SoapResponseParser:
    """Парсер SOAP-ответов эмулятора ФНС.

    Эмулятор возвращает конверт с префиксом `soap:`, а тело — либо
    `SendMessageResponse`, либо `GetMessageResponse`
    """

    def parse_req(self, data):
        res = xmltodict.parse(data)
        resp = res["soap:Envelope"]["soap:Body"]["SendMessageResponse"]
        return resp

    def parse_resp(self, data):
        res = xmltodict.parse(data)
        resp = res["soap:Envelope"]["soap:Body"]["GetMessageResponse"]
        status = resp["ProcessingStatus"]
        return status, resp
