from baserow_premium.license.constants import AUTHORITY_RESPONSE_OK
from baserow_premium.license.handler import LicenseHandler
from baserow_premium.license.plugin import LicensePlugin
from baserow_premium.license.registries import license_type_registry


class AlwaysEnabledLicensePlugin(LicensePlugin):
    """
    Makes every registered license type available instance-wide.

    The regular license implementation remains intact so upstream changes can still be
    merged and tested independently from this distribution policy.
    """

    def get_active_instance_wide_license_types(self, user):
        yield from license_type_registry.get_all()


class LocalOnlyLicenseHandler(LicenseHandler):
    """
    Keeps license administration local and prevents authority network requests.
    """

    @classmethod
    def fetch_license_status_with_authority(
        cls, license_payloads, extra_license_info=None
    ):
        return {
            payload.decode() if isinstance(payload, bytes) else payload: {
                "type": AUTHORITY_RESPONSE_OK,
                "detail": "",
            }
            for payload in license_payloads
        }
