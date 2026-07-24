import base64
import hashlib
import hmac
import json
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

import pytest
from requests import Timeout

from baserow.contrib.integrations.dingtalk.integration_types import (
    DingTalkCustomRobotIntegrationType,
)
from baserow.contrib.integrations.dingtalk.models import (
    DingTalkCustomRobotIntegration,
)
from baserow.contrib.integrations.dingtalk.service_types import (
    DingTalkSendMessageServiceType,
)
from baserow.core.integrations.registries import integration_type_registry
from baserow.core.integrations.service import IntegrationService
from baserow.core.models import WorkspaceUser
from baserow.core.registries import ImportExportConfig
from baserow.core.services.exceptions import (
    InvalidContextContentDispatchException,
    ServiceImproperlyConfiguredDispatchException,
    UnexpectedDispatchException,
)
from baserow.core.services.handler import ServiceHandler
from baserow.test_utils.helpers import AnyInt
from baserow.test_utils.pytest_conftest import FakeDispatchContext

WEBHOOK_URL = "https://oapi.dingtalk.com/robot/send?access_token=test-access-token"


def create_integration_and_service(
    data_fixture,
    *,
    secret="",
    message_type="text",
    title="''",
    text="'Hello from Baserow!'",
    baserow_user_ids="''",
    at_mobiles="''",
    at_user_ids="''",
    is_at_all=False,
):
    user = data_fixture.create_user()
    application = data_fixture.create_automation_application(user=user)
    integration = IntegrationService().create_integration(
        user,
        integration_type_registry.get("dingtalk_custom_robot"),
        application=application,
        webhook_url=WEBHOOK_URL,
        secret=secret,
    )
    service = ServiceHandler().create_service(
        DingTalkSendMessageServiceType(),
        integration=integration,
        message_type=message_type,
        title=title,
        text=text,
        baserow_user_ids=baserow_user_ids,
        at_mobiles=at_mobiles,
        at_user_ids=at_user_ids,
        is_at_all=is_at_all,
    )
    return user, application, integration, service


@pytest.mark.django_db
def test_dingtalk_custom_robot_integration_creation(data_fixture):
    user, application, integration, _ = create_integration_and_service(data_fixture)

    assert integration.application_id == application.id
    assert integration.webhook_url == WEBHOOK_URL
    assert isinstance(integration, DingTalkCustomRobotIntegration)


@pytest.mark.django_db
def test_dingtalk_custom_robot_integration_export_and_import(data_fixture):
    user, application, integration, _ = create_integration_and_service(
        data_fixture, secret="SEC-test-secret"
    )
    integration_type = integration.get_type()

    serialized = json.loads(json.dumps(integration_type.export_serialized(integration)))
    assert serialized == {
        "id": AnyInt(),
        "type": "dingtalk_custom_robot",
        "webhook_url": WEBHOOK_URL,
        "secret": "SEC-test-secret",
        "name": "",
        "order": "1.00000000000000000000",
    }

    redacted = integration_type.export_serialized(
        integration,
        import_export_config=ImportExportConfig(
            include_permission_data=False,
            reduce_disk_space_usage=False,
            exclude_sensitive_data=True,
        ),
    )
    assert redacted["webhook_url"] is None
    assert redacted["secret"] is None

    imported = DingTalkCustomRobotIntegrationType().import_serialized(
        application,
        {
            "id": 999,
            "type": "dingtalk_custom_robot",
            "webhook_url": None,
            "secret": None,
        },
        {},
        lambda value, default: value,
    )
    assert imported.webhook_url == ""
    assert imported.secret == ""
    assert imported.application_id == application.id


@pytest.mark.django_db
def test_dispatch_text_with_baserow_users_and_direct_mentions(data_fixture):
    _, application, _, service = create_integration_and_service(
        data_fixture,
        baserow_user_ids="'2'",
        at_mobiles="'13800138000,13900139000'",
        at_user_ids="'ding-user-1'",
    )
    mentioned_user = data_fixture.create_user(phone="13800138000")
    WorkspaceUser.objects.create(
        workspace=application.workspace,
        user=mentioned_user,
        order=1,
        permissions="MEMBER",
    )
    service.baserow_user_ids = f"'{mentioned_user.id}'"
    service.save()

    response = Mock()
    response.json.return_value = {"errcode": 0, "errmsg": "ok"}
    request = Mock(return_value=response)

    with patch(
        "baserow.contrib.integrations.dingtalk.service_types.get_http_request_function",
        return_value=request,
    ):
        result = service.get_type().dispatch(service, FakeDispatchContext())

    request.assert_called_once_with(
        method="POST",
        url=WEBHOOK_URL,
        json={
            "msgtype": "text",
            "text": {"content": "Hello from Baserow!"},
            "at": {
                "atMobiles": ["13800138000", "13900139000"],
                "atUserIds": ["ding-user-1"],
                "isAtAll": False,
            },
        },
        timeout=10,
    )
    assert result.data == {"errcode": 0, "errmsg": "ok"}


@pytest.mark.django_db
def test_dispatch_signed_markdown_and_at_all(data_fixture):
    _, _, _, service = create_integration_and_service(
        data_fixture,
        secret="SEC-test-secret",
        message_type="markdown",
        title="'Alert'",
        text="'**Something happened**'",
        at_mobiles="'13800138000'",
        at_user_ids="'ding-user-1'",
        is_at_all=True,
    )
    response = Mock()
    response.json.return_value = {"errcode": 0, "errmsg": "ok"}
    request = Mock(return_value=response)

    with (
        patch(
            "baserow.contrib.integrations.dingtalk.service_types.get_http_request_function",
            return_value=request,
        ),
        patch(
            "baserow.contrib.integrations.dingtalk.service_types.time.time",
            return_value=1_700_000_000,
        ),
    ):
        service.get_type().dispatch(service, FakeDispatchContext())

    call = request.call_args.kwargs
    query = parse_qs(urlsplit(call["url"]).query)
    timestamp = "1700000000000"
    expected_sign = base64.b64encode(
        hmac.new(
            b"SEC-test-secret",
            f"{timestamp}\nSEC-test-secret".encode(),
            hashlib.sha256,
        ).digest()
    ).decode()
    assert query == {
        "access_token": ["test-access-token"],
        "timestamp": [timestamp],
        "sign": [expected_sign],
    }
    assert call["json"] == {
        "msgtype": "markdown",
        "markdown": {
            "title": "Alert",
            "text": "**Something happened**",
        },
        "at": {"atMobiles": [], "atUserIds": [], "isAtAll": True},
    }


@pytest.mark.django_db
def test_dispatch_rejects_non_workspace_user_and_dingtalk_error(data_fixture):
    _, _, _, service = create_integration_and_service(data_fixture)
    outsider = data_fixture.create_user(phone="13800138000")
    service.baserow_user_ids = f"'{outsider.id}'"
    service.save()

    with pytest.raises(InvalidContextContentDispatchException):
        service.get_type().dispatch(service, FakeDispatchContext())

    service.baserow_user_ids = "''"
    service.save()
    response = Mock()
    response.json.return_value = {
        "errcode": 310000,
        "errmsg": "keywords not in content",
    }
    with (
        patch(
            "baserow.contrib.integrations.dingtalk.service_types.get_http_request_function",
            return_value=Mock(return_value=response),
        ),
        pytest.raises(ServiceImproperlyConfiguredDispatchException),
    ):
        service.get_type().dispatch(service, FakeDispatchContext())


@pytest.mark.django_db
def test_dispatch_rejects_workspace_user_without_phone(data_fixture):
    _, application, _, service = create_integration_and_service(data_fixture)
    mentioned_user = data_fixture.create_user(phone="")
    WorkspaceUser.objects.create(
        workspace=application.workspace,
        user=mentioned_user,
        order=1,
        permissions="MEMBER",
    )
    service.baserow_user_ids = f"'{mentioned_user.id}'"
    service.save()

    with pytest.raises(
        InvalidContextContentDispatchException, match="must have a phone number"
    ):
        service.get_type().dispatch(service, FakeDispatchContext())


@pytest.mark.django_db
@pytest.mark.parametrize(
    "request_mock",
    [
        Mock(side_effect=Timeout("timed out")),
        Mock(return_value=Mock(json=Mock(return_value=[]))),
    ],
)
def test_dispatch_maps_transport_and_invalid_response_errors(
    data_fixture, request_mock
):
    _, _, _, service = create_integration_and_service(data_fixture)

    with (
        patch(
            "baserow.contrib.integrations.dingtalk.service_types.get_http_request_function",
            return_value=request_mock,
        ),
        pytest.raises(UnexpectedDispatchException),
    ):
        service.get_type().dispatch(service, FakeDispatchContext())


@pytest.mark.django_db
def test_dingtalk_service_schema(data_fixture):
    _, _, _, service = create_integration_and_service(data_fixture)

    assert service.get_type().generate_schema(service) == {
        "title": f"DingTalkSendMessage{service.id}Schema",
        "type": "object",
        "properties": {
            "errcode": {"type": "integer", "title": "Error code"},
            "errmsg": {"type": "string", "title": "Error message"},
        },
    }
