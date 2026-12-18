SEND_MESSAGE_REQUEST_TEMPLATE = """
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" xmlns:a="urn://x-artefacts-gnivc-ru/inplat/servin/OpenApiAsyncMessageConsumerService/types/1.0" xmlns:f="urn://x-artefacts-gnivc-ru/ais3/SMZ/SmzPartnersIntegrationService/types/1.0">
<s:Body>
<a:SendMessageRequest>
<a:Message>
{body}
</a:Message>
</a:SendMessageRequest>
</s:Body>
</s:Envelope>
"""

GET_MESSAGE_REQUEST_TEMPLATE = """
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" xmlns:a="urn://x-artefacts-gnivc-ru/inplat/servin/OpenApiAsyncMessageConsumerService/types/1.0">
<s:Body>
<a:GetMessageRequest>
{body}
</a:GetMessageRequest>
</s:Body>
</s:Envelope>
"""
