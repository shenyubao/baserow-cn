from unittest.mock import patch

import pytest

from baserow_enterprise.features import DATA_SYNC, RBAC, SSO
from baserow_premium.api.settings.settings_types import InstanceWideSettingsDataType
from baserow_premium.api.user.user_data_types import ActiveLicensesDataType
from baserow_premium.license.constants import AUTHORITY_RESPONSE_OK
from baserow_premium.license.features import PREMIUM
from baserow_premium.license.handler import LicenseHandler
from baserow_premium.license.policy import LocalOnlyLicenseHandler
from baserow_premium.license.registries import license_type_registry
from baserow_premium.plugins import PremiumPlugin


@pytest.mark.django_db
def test_production_license_policy_enables_all_registered_features(
    data_fixture, mutable_plugin_registry
):
    user = data_fixture.create_user()
    workspace = data_fixture.create_workspace(user=user)
    mutable_plugin_registry.registry[PremiumPlugin.type] = PremiumPlugin()

    for feature in [PREMIUM, RBAC, SSO, DATA_SYNC]:
        assert LicenseHandler.instance_has_feature(feature)
        assert LicenseHandler.user_has_feature(feature, user, workspace)

    assert not LicenseHandler.instance_has_feature("UNKNOWN_FEATURE")


@pytest.mark.django_db
def test_production_license_policy_reports_all_registered_license_types(
    data_fixture, mutable_plugin_registry
):
    user = data_fixture.create_user()
    mutable_plugin_registry.registry[PremiumPlugin.type] = PremiumPlugin()
    expected = {
        license_type.type: True for license_type in license_type_registry.get_all()
    }

    assert ActiveLicensesDataType().get_user_data(user, None) == {
        "instance_wide": expected,
        "per_workspace": {},
    }
    assert InstanceWideSettingsDataType().get_settings_data(None) == expected


def test_local_only_license_handler_does_not_contact_authority():
    with patch("baserow_premium.license.handler.requests.post") as request:
        response = LocalOnlyLicenseHandler.fetch_license_status_with_authority(
            ["license"]
        )

    request.assert_not_called()
    assert response == {
        "license": {
            "type": AUTHORITY_RESPONSE_OK,
            "detail": "",
        }
    }
