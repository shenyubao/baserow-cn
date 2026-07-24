from urllib.parse import parse_qs, urlsplit

from rest_framework import serializers


def validate_dingtalk_webhook_url(value: str) -> str:
    parsed = urlsplit(value)
    query = parse_qs(parsed.query)
    if (
        parsed.scheme != "https"
        or parsed.hostname != "oapi.dingtalk.com"
        or parsed.path.rstrip("/") != "/robot/send"
        or not query.get("access_token")
    ):
        raise serializers.ValidationError(
            "Enter a valid DingTalk custom robot webhook URL.",
            code="invalid_dingtalk_webhook",
        )
    return value
