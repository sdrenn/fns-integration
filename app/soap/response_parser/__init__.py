import xmltodict


class SoapResponseParser:
    def parse_req(self, data):
        res = xmltodict.parse(data)
        print(res)
        message_id = res["soap:Envelope"]["soap:Body"]["SendMessageResponse"][
            "MessageId"
        ]
        print(message_id)
        return message_id

    def parse_resp(self, data):
        res = xmltodict.parse(data)
        resp = res["soap:Envelope"]["soap:Body"]["GetMessageResponse"]
        status = resp["ProcessingStatus"]
        print(status)
        print(resp)
        return status, resp
