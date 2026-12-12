"""Config-flow tests: the reauth step must restore the entry's brand.

A non-Volkswagen user (e.g. Škoda or Cupra) who re-authenticates has to log in
against their own brand's OIDC client. The reauth step therefore has to read
CONF_BRAND back from the stored entry data; otherwise it falls back to the
Volkswagen default and the login fails for everyone else.
"""
from __future__ import annotations

from unittest.mock import patch

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.cupra_eu_data_act.api import ConsentRequiredError
from custom_components.cupra_eu_data_act.brands import DEFAULT_BRAND, get_brand
from custom_components.cupra_eu_data_act.config_flow import EudaConfigFlow
from custom_components.cupra_eu_data_act.const import (
    CONF_BRAND,
    CONF_COUNTRY,
    CONF_CREATE_UTILITY_METERS,
    CONF_EMAIL,
    CONF_IDENTIFIER,
    CONF_LANGUAGE,
    CONF_PASSWORD,
    CONF_STALE_SNAPSHOT_HOURS,
    CONF_VIN,
    DEFAULT_COUNTRY,
    DEFAULT_LANGUAGE,
    DOMAIN,
)

CLIENT_PATH = "custom_components.cupra_eu_data_act.config_flow.EudaApiClient"


def _make_flow(hass) -> EudaConfigFlow:
    """Build a flow with a mutable context (needed for async_set_unique_id)."""
    flow = EudaConfigFlow()
    flow.hass = hass
    # Direct construction leaves context as mappingproxy; HA mutates it.
    flow.context = {}
    return flow


def _fake_client_capturing(captured: dict):
    """Stand-in EudaApiClient that records the brand/locale and logs in cleanly."""

    class _FakeClient:
        def __init__(self, session, email, password, brand, **kwargs) -> None:
            captured["brand"] = brand
            captured["country"] = kwargs.get("country")
            captured["language"] = kwargs.get("language")

        async def async_login(self) -> None:
            return None

        async def async_list_vehicles(self) -> list[dict]:
            return [{"vin": "WVWZZZTESTVIN0001"}]

    return _FakeClient


async def test_reauth_restores_non_default_brand(hass) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_BRAND: "skoda",
            CONF_EMAIL: "owner@example.com",
            CONF_PASSWORD: "old-secret",
            CONF_COUNTRY: "cz",
            CONF_LANGUAGE: "cs",
            CONF_VIN: "WVWZZZTESTVIN0001",
            CONF_IDENTIFIER: "ident-1",
        },
        unique_id="WVWZZZTESTVIN0001",
    )
    entry.add_to_hass(hass)

    flow = _make_flow(hass)

    result = await flow.async_step_reauth(dict(entry.data))
    # The regression: brand restored from the entry, not left at the default.
    assert flow._brand == "skoda"
    assert flow._country == "cz"
    assert flow._language == "cs"
    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"

    captured: dict = {}
    with patch(CLIENT_PATH, _fake_client_capturing(captured)):
        assert await flow._async_try_login() is None
    # ...and it is the brand handed to the API client.
    assert captured["brand"] == get_brand("skoda")
    assert captured["country"] == "cz"
    assert captured["language"] == "cs"


async def test_login_held_on_consent_pages_reports_consent_required(hass) -> None:
    class _ConsentClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        async def async_login(self) -> None:
            raise ConsentRequiredError("refused to skip them (HTTP 500)")

    flow = _make_flow(hass)
    await flow.async_step_reauth({CONF_EMAIL: "owner@example.com"})
    with patch(CLIENT_PATH, _ConsentClient):
        assert await flow._async_try_login() == "consent_required"


async def test_reauth_defaults_brand_when_absent(hass) -> None:
    # Entries created before multi-brand support have no CONF_BRAND; they must
    # fall back to the default brand for backward compatibility.
    flow = _make_flow(hass)

    await flow.async_step_reauth({CONF_EMAIL: "legacy@example.com"})
    assert flow._brand == DEFAULT_BRAND
    assert flow._country == DEFAULT_COUNTRY
    assert flow._language == DEFAULT_LANGUAGE


async def test_user_step_shows_brand_selector(hass) -> None:
    # The first step offers a brand choice in the same form as credentials.
    flow = _make_flow(hass)

    form = await flow.async_step_user(None)
    assert form["type"] == "form"
    assert form["step_id"] == "user"
    # Brand field present in the schema.
    schema_keys = {str(k) for k in form["data_schema"].schema}
    assert CONF_BRAND in schema_keys
    assert CONF_COUNTRY in schema_keys


async def test_vehicle_step_creates_entry_without_identifier(hass) -> None:
    """Missing portal subscription must not block setup (issue #40)."""
    flow = _make_flow(hass)
    flow._brand = "volkswagen"
    flow._email = "owner@example.com"
    flow._password = "secret"
    flow._country = "es"
    flow._language = "es"
    flow._vehicles = [{"vin": "WVWZZZTESTVIN0001", "nickname": "ID.4"}]

    class _FakeClient:
        def __init__(self, session, email, password, brand, **kwargs) -> None:
            pass

        async def async_login(self) -> None:
            return None

        async def async_get_metadata(self, vin: str) -> dict:
            return {"Name": "ID.4"}

    with patch(CLIENT_PATH, _FakeClient):
        result = await flow.async_step_vehicle({CONF_VIN: "WVWZZZTESTVIN0001"})

    assert result["type"] == "create_entry"
    assert result["data"][CONF_IDENTIFIER] == ""
    assert result["data"][CONF_VIN] == "WVWZZZTESTVIN0001"
    assert result["data"][CONF_COUNTRY] == "es"
    assert result["data"][CONF_LANGUAGE] == "es"


async def test_vehicle_step_creates_entry_when_metadata_fetch_fails(hass) -> None:
    from custom_components.cupra_eu_data_act.api import ApiError

    flow = _make_flow(hass)
    flow._brand = "volkswagen"
    flow._email = "owner@example.com"
    flow._password = "secret"
    flow._vehicles = [{"vin": "WVWZZZTESTVIN0001"}]

    class _FakeClient:
        def __init__(self, session, email, password, brand, **kwargs) -> None:
            pass

        async def async_login(self) -> None:
            return None

        async def async_get_metadata(self, vin: str) -> dict:
            raise ApiError("GET metadata -> HTTP 500", status=500)

    with patch(CLIENT_PATH, _FakeClient):
        result = await flow.async_step_vehicle({CONF_VIN: "WVWZZZTESTVIN0001"})

    assert result["type"] == "create_entry"
    assert result["data"][CONF_IDENTIFIER] == ""
    assert result["data"][CONF_COUNTRY] == DEFAULT_COUNTRY
    assert result["data"][CONF_LANGUAGE] == DEFAULT_LANGUAGE


async def test_user_step_passes_locale_to_client(hass) -> None:
    flow = _make_flow(hass)
    captured: dict = {}

    with patch(CLIENT_PATH, _fake_client_capturing(captured)):
        result = await flow.async_step_user(
            {
                CONF_BRAND: "cupra",
                CONF_EMAIL: "es@example.com",
                CONF_PASSWORD: "secret",
                CONF_COUNTRY: "ES",
            }
        )

    assert result["type"] == "form"
    assert result["step_id"] == "vehicle"
    assert captured["country"] == "es"
    assert captured["language"] == "es"
    assert flow._country == "es"
    assert flow._language == "es"


async def test_options_flow_sets_stale_hours(hass) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_VIN: "WVWZZZTESTVIN0001", CONF_IDENTIFIER: "ident-1"},
        unique_id="WVWZZZTESTVIN0001",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_STALE_SNAPSHOT_HOURS: 36,
            CONF_CREATE_UTILITY_METERS: True,
        },
    )
    assert result["type"] == "create_entry"
    assert entry.options[CONF_STALE_SNAPSHOT_HOURS] == 36
    assert entry.options[CONF_CREATE_UTILITY_METERS] is True
