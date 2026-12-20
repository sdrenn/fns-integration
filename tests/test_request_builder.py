from app.soap import request_builder

send_expected = """
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" xmlns:a="urn://x-artefacts-gnivc-ru/inplat/servin/OpenApiAsyncMessageConsumerService/types/1.0" xmlns:f="urn://x-artefacts-gnivc-ru/ais3/SMZ/SmzPartnersIntegrationService/types/1.0">
<s:Body>
<a:SendMessageRequest>
<a:Message>
<f:PostBindPartnerWithPhoneRequest>
<f:Phone>+79990000001</f:Phone>
<f:Permissions>INCOME_LIST</f:Permissions>
</f:PostBindPartnerWithPhoneRequest>
</a:Message>
</a:SendMessageRequest>
</s:Body>
</s:Envelope>
"""
get_expected = """
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" xmlns:a="urn://x-artefacts-gnivc-ru/inplat/servin/OpenApiAsyncMessageConsumerService/types/1.0">
<s:Body>
<a:GetMessageRequest>
<a:MessageId>111</a:MessageId>
</a:GetMessageRequest>
</s:Body>
</s:Envelope>
"""


def test_request_send():
    assert request_builder.build_send_msg(
        "PostBindPartnerWithPhoneRequest",
        {"Phone": "+79990000001", "Permissions": ["INCOME_LIST"]},
    ) == "".join(send_expected.strip("\n").split("\n"))


def test_request_get():
    assert request_builder.build_get_msg(
        {"MessageId": "111"},
    ) == "".join(get_expected.strip("\n").split("\n"))


def test_request_send_multiple_permissions():
    xml = request_builder.build_send_msg(
        "PostBindPartnerWithPhoneRequest",
        {"Phone": "+79990000001", "Permissions": ["INCOME_LIST", "TAX_PAYMENT"]},
    )
    assert xml.count("<f:Permissions>") == 2
    assert "<f:Permissions>INCOME_LIST</f:Permissions>" in xml
    assert "<f:Permissions>TAX_PAYMENT</f:Permissions>" in xml
