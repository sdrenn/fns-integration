from app.soap.response_parser import SoapResponseParser

SEND_RESP = """<?xml version='1.0' encoding='utf-8'?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body>
<SendMessageResponse xmlns="urn://x-artefacts-gnivc-ru/inplat/servin/OpenApiAsyncMessageConsumerService/types/1.0">
<MessageId>1ac3163d-d884-4875-8254-5de214196a15</MessageId>
</SendMessageResponse>
</soap:Body>
</soap:Envelope>"""

GET_RESP = """<?xml version='1.0' encoding='utf-8'?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body>
<GetMessageResponse xmlns="urn://x-artefacts-gnivc-ru/inplat/servin/OpenApiAsyncMessageConsumerService/types/1.0">
<ProcessingStatus>COMPLETED</ProcessingStatus>
<Message>
<PostBindPartnerWithPhoneResponse xmlns="urn://x-artefacts-gnivc-ru/ais3/SMZ/SmzPartnersIntegrationService/types/1.0">
<Id>728169d5-8865-4c07-bc74-37a9d8e1013e</Id>
</PostBindPartnerWithPhoneResponse>
</Message>
</GetMessageResponse>
</soap:Body>
</soap:Envelope>"""

FAULT_RESP = """<?xml version='1.0' encoding='utf-8'?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
<soap:Body>
<soap:Fault>
<faultcode>soap:Server</faultcode>
<faultstring>Internal error</faultstring>
</soap:Fault>
</soap:Body>
</soap:Envelope>"""


def test_parse_req():
    parser = SoapResponseParser()
    resp = parser.parse_req(SEND_RESP)
    assert resp["MessageId"] == "1ac3163d-d884-4875-8254-5de214196a15"


def test_parse_resp_completed():
    parser = SoapResponseParser()
    status, resp = parser.parse_resp(GET_RESP)
    assert status == "COMPLETED"
    assert resp["Message"]["PostBindPartnerWithPhoneResponse"]["Id"] == (
        "728169d5-8865-4c07-bc74-37a9d8e1013e"
    )
