import base64
import hashlib
import hmac
import time
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

from loguru import logger
from requests import exceptions as request_exceptions
from rest_framework import serializers

from baserow.contrib.integrations.dingtalk.integration_types import (
    DingTalkCustomRobotIntegrationType,
)
from baserow.contrib.integrations.dingtalk.models import DingTalkSendMessageService
from baserow.contrib.integrations.utils import get_http_request_function
from baserow.core.formula import BaserowFormulaObject
from baserow.core.formula.validator import ensure_array, ensure_string
from baserow.core.models import UserProfile
from baserow.core.services.dispatch_context import DispatchContext
from baserow.core.services.exceptions import (
    InvalidContextContentDispatchException,
    ServiceImproperlyConfiguredDispatchException,
    UnexpectedDispatchException,
)
from baserow.core.services.registries import DispatchTypes, ServiceType
from baserow.core.services.types import DispatchResult, FormulaToResolve, ServiceDict


def _ensure_string_array(value: Any) -> list[str]:
    return [ensure_string(item, allow_empty=False) for item in ensure_array(value)]


def _ensure_baserow_user_ids(value: Any) -> list[int]:
    user_ids = []
    for item in ensure_array(value):
        if isinstance(item, dict):
            item = item.get("id")
        try:
            user_ids.append(int(item))
        except (TypeError, ValueError) as exc:
            raise ValidationError(
                "Baserow users must contain valid user IDs."
            ) from exc
    return user_ids


def _deduplicate(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


class DingTalkSendMessageServiceType(ServiceType):
    type = "dingtalk_send_message"
    model_class = DingTalkSendMessageService
    dispatch_types = [DispatchTypes.ACTION]
    integration_type = DingTalkCustomRobotIntegrationType.type

    allowed_fields = [
        "integration_id",
        "message_type",
        "title",
        "text",
        "baserow_user_ids",
        "at_mobiles",
        "at_user_ids",
        "is_at_all",
    ]
    serializer_field_names = allowed_fields
    public_serializer_field_names = allowed_fields
    simple_formula_fields = [
        "title",
        "text",
        "baserow_user_ids",
        "at_mobiles",
        "at_user_ids",
    ]

    class SerializedDict(ServiceDict):
        message_type: str
        title: BaserowFormulaObject
        text: BaserowFormulaObject
        baserow_user_ids: BaserowFormulaObject
        at_mobiles: BaserowFormulaObject
        at_user_ids: BaserowFormulaObject
        is_at_all: bool

    @property
    def serializer_field_overrides(self):
        from baserow.core.formula.serializers import FormulaSerializerField

        return {
            "integration_id": serializers.IntegerField(
                required=False,
                allow_null=True,
                help_text="The ID of the DingTalk custom robot integration.",
            ),
            "message_type": serializers.ChoiceField(
                choices=DingTalkSendMessageService.MessageType.choices,
                required=False,
                default=DingTalkSendMessageService.MessageType.TEXT,
            ),
            "title": FormulaSerializerField(
                help_text=DingTalkSendMessageService._meta.get_field("title").help_text,
            ),
            "text": FormulaSerializerField(
                help_text=DingTalkSendMessageService._meta.get_field("text").help_text,
            ),
            "baserow_user_ids": FormulaSerializerField(
                help_text=DingTalkSendMessageService._meta.get_field(
                    "baserow_user_ids"
                ).help_text,
            ),
            "at_mobiles": FormulaSerializerField(
                help_text=DingTalkSendMessageService._meta.get_field(
                    "at_mobiles"
                ).help_text,
            ),
            "at_user_ids": FormulaSerializerField(
                help_text=DingTalkSendMessageService._meta.get_field(
                    "at_user_ids"
                ).help_text,
            ),
            "is_at_all": serializers.BooleanField(required=False, default=False),
        }

    @property
    def public_serializer_field_overrides(self):
        return self.serializer_field_overrides

    def formulas_to_resolve(
        self, service: DingTalkSendMessageService
    ) -> list[FormulaToResolve]:
        return [
            FormulaToResolve("title", service.title, ensure_string, 'property "title"'),
            FormulaToResolve(
                "text",
                service.text,
                lambda value: ensure_string(value, allow_empty=False),
                'property "text"',
            ),
            FormulaToResolve(
                "baserow_user_ids",
                service.baserow_user_ids,
                _ensure_baserow_user_ids,
                'property "baserow_user_ids"',
            ),
            FormulaToResolve(
                "at_mobiles",
                service.at_mobiles,
                _ensure_string_array,
                'property "at_mobiles"',
            ),
            FormulaToResolve(
                "at_user_ids",
                service.at_user_ids,
                _ensure_string_array,
                'property "at_user_ids"',
            ),
        ]

    def _get_baserow_user_mobiles(
        self,
        service: DingTalkSendMessageService,
        user_ids: list[int],
    ) -> list[str]:
        user_ids = list(dict.fromkeys(user_ids))
        if not user_ids:
            return []

        workspace_id = service.integration.application.workspace_id
        profiles = {
            user_id: phone
            for user_id, phone in UserProfile.objects.filter(
                user_id__in=user_ids,
                user__workspaceuser__workspace_id=workspace_id,
            ).values_list("user_id", "phone")
        }
        missing_users = [user_id for user_id in user_ids if user_id not in profiles]
        if missing_users:
            raise InvalidContextContentDispatchException(
                "All mentioned Baserow users must belong to the workflow workspace. "
                f"Invalid user IDs: {missing_users}."
            )

        users_without_phone = [
            user_id for user_id in user_ids if not profiles[user_id].strip()
        ]
        if users_without_phone:
            raise InvalidContextContentDispatchException(
                "All mentioned Baserow users must have a phone number. "
                f"Missing phone numbers for user IDs: {users_without_phone}."
            )
        return [profiles[user_id].strip() for user_id in user_ids]

    def _get_webhook_url(self, webhook_url: str, secret: str) -> str:
        if not secret:
            return webhook_url

        timestamp = str(int(time.time() * 1000))
        string_to_sign = f"{timestamp}\n{secret}"
        signature = base64.b64encode(
            hmac.new(
                secret.encode("utf-8"),
                string_to_sign.encode("utf-8"),
                digestmod=hashlib.sha256,
            ).digest()
        ).decode("utf-8")

        parsed = urlsplit(webhook_url)
        query = parse_qsl(parsed.query, keep_blank_values=True)
        query.extend([("timestamp", timestamp), ("sign", signature)])
        return urlunsplit(
            (
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                urlencode(query),
                parsed.fragment,
            )
        )

    def dispatch_data(
        self,
        service: DingTalkSendMessageService,
        resolved_values: Dict[str, Any],
        dispatch_context: DispatchContext,
    ) -> Dict[str, Any]:
        if (
            service.message_type == DingTalkSendMessageService.MessageType.MARKDOWN
            and not resolved_values["title"]
        ):
            raise InvalidContextContentDispatchException(
                "A title is required for Markdown messages."
            )

        if service.is_at_all:
            at_mobiles = []
            at_user_ids = []
        else:
            baserow_mobiles = self._get_baserow_user_mobiles(
                service, resolved_values["baserow_user_ids"]
            )
            at_mobiles = _deduplicate(
                [*baserow_mobiles, *resolved_values["at_mobiles"]]
            )
            at_user_ids = _deduplicate(resolved_values["at_user_ids"])

        payload: dict[str, Any] = {
            "msgtype": service.message_type,
            "at": {
                "atMobiles": at_mobiles,
                "atUserIds": at_user_ids,
                "isAtAll": service.is_at_all,
            },
        }
        if service.message_type == DingTalkSendMessageService.MessageType.MARKDOWN:
            payload["markdown"] = {
                "title": resolved_values["title"],
                "text": resolved_values["text"],
            }
        else:
            payload["text"] = {"content": resolved_values["text"]}

        integration = service.integration.specific
        webhook_url = self._get_webhook_url(integration.webhook_url, integration.secret)
        try:
            response = get_http_request_function()(
                method="POST",
                url=webhook_url,
                json=payload,
                timeout=10,
            )
            response.raise_for_status()
            response_data = response.json()
            if not isinstance(response_data, dict):
                raise ValueError("DingTalk returned a non-object response.")
        except request_exceptions.RequestException as exc:
            raise UnexpectedDispatchException(str(exc)) from exc
        except (TypeError, ValueError) as exc:
            raise UnexpectedDispatchException(
                f"Invalid response from DingTalk: {str(exc)}"
            ) from exc
        except Exception as exc:
            logger.exception("Error while sending a DingTalk robot message")
            raise UnexpectedDispatchException(f"Unknown error: {str(exc)}") from exc

        if response_data.get("errcode") != 0:
            raise ServiceImproperlyConfiguredDispatchException(
                "DingTalk rejected the message "
                f"({response_data.get('errcode', 'unknown')}): "
                f"{response_data.get('errmsg', 'Unknown error')}."
            )
        return {
            "errcode": response_data["errcode"],
            "errmsg": response_data.get("errmsg", "ok"),
        }

    def dispatch_transform(self, data):
        return DispatchResult(data=data)

    def get_schema_name(self, service: DingTalkSendMessageService) -> str:
        return f"DingTalkSendMessage{service.id}Schema"

    def generate_schema(
        self,
        service: DingTalkSendMessageService,
        allowed_fields: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        properties = {}
        if allowed_fields is None or "errcode" in allowed_fields:
            properties["errcode"] = {"type": "integer", "title": _("Error code")}
        if allowed_fields is None or "errmsg" in allowed_fields:
            properties["errmsg"] = {"type": "string", "title": _("Error message")}
        return {
            "title": self.get_schema_name(service),
            "type": "object",
            "properties": properties,
        }
