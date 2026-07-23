from unittest.mock import patch

from django.test.utils import override_settings

import pytest

from baserow_premium.license.policy import LocalOnlyLicenseHandler


@pytest.mark.django_db
@patch.object(LocalOnlyLicenseHandler, "check_licenses")
def test_license_check(check_licenses_handler_func_mock, premium_data_fixture):
    from baserow_premium.license.tasks import license_check

    license_check()

    assert not check_licenses_handler_func_mock.called

    premium_data_fixture.create_premium_license()
    license_check()

    assert check_licenses_handler_func_mock.called


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_license_check_does_not_contact_authority(premium_data_fixture):
    from baserow_premium.license.tasks import license_check

    license_object = premium_data_fixture.create_premium_license()
    assert license_object.valid_payload

    with patch("baserow_premium.license.handler.requests.post") as request:
        license_check()

    request.assert_not_called()
    license_object.refresh_from_db()
    assert license_object.last_check is not None
