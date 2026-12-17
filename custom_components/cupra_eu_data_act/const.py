"""Constants for the VW Group EU Data Act integration."""
from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
import re

DOMAIN = "cupra_eu_data_act"
LIBRARY_NAME = "HA-VAG-EU-Data-Act"

_HTTP_TOKEN_INVALID = re.compile(r"[^!#$%&'*+\-.^_`|~0-9A-Za-z]")


def _http_token(value: object, fallback: str) -> str:
    """Return an RFC 9110 token suitable for a User-Agent product."""
    token = _HTTP_TOKEN_INVALID.sub("-", str(value)).strip("-")
    return token or fallback


def _integration_version() -> str:
    """Read the canonical integration version from the HA manifest."""
    try:
        manifest = json.loads(Path(__file__).with_name("manifest.json").read_text("utf-8"))
    except (OSError, ValueError, TypeError):
        return "unknown"
    if not isinstance(manifest, dict):
        return "unknown"
    return _http_token(manifest.get("version", ""), "unknown")


USER_AGENT = f"{_http_token(LIBRARY_NAME, 'HA-VAG-EU-Data-Act')}/{_integration_version()}"


def raw_unique_id(vin: str, key: str) -> str:
    """Unique_id for a raw data-point sensor.

    Dataset ``key`` UUIDs are shared across vehicles, so they must be namespaced
    by VIN to avoid collisions between config entries (one entry's entity would
    otherwise be dropped by the registry).
    """
    return f"{vin}_{key}"

# --- Portal / OIDC endpoints ---------------------------------------------
BASE_URL = "https://eu-data-act.vwgroup-datahub.com"
IDENTITY_BASE = "https://identity.vwgroup.io"
# VW moves brands from the classic IdP to the group IdP one at a time (#98).
IDENTITY_HOSTS = frozenset({"identity.vwgroup.io", "group.identity.vwgroup.io"})
CALLBACK_LOGIN_PATH = "/services/callbacklogin"
# Portal servlet behind the login button; answers HTTP 500 without a Referer.
AUTH_START_PATH = "/services/redirect/authentication"

OIDC_AUTHORIZE_URL = IDENTITY_BASE + "/oidc/v1/authorize"
OIDC_SCOPE = "openid cars profile"
OIDC_REDIRECT_URI = BASE_URL + "/login"
DEFAULT_COUNTRY = "de"
DEFAULT_LANGUAGE = "de"

# proxy_api paths (relative to BASE_URL)
VEHICLES_PATH = "/proxy_api/consent/me/vehicles"
RELATION_PATH = "/proxy_api/vum/v2/users/me/relations/{vin}"
METADATA_PATH = "/proxy_api/euda-apim/datarequest/vehicles/{vin}/metadata/partial"
LIST_PATH = "/proxy_api/euda-apim/datadelivery/vehicles/{vin}/{identifier}/list"
DOWNLOAD_PATH = "/proxy_api/euda-apim/datadelivery/vehicles/{vin}/{identifier}/download"

# --- Config entry keys ----------------------------------------------------
CONF_BRAND = "brand"
CONF_EMAIL = "email"
CONF_PASSWORD = "password"
CONF_VIN = "vin"
CONF_IDENTIFIER = "identifier"
CONF_NICKNAME = "nickname"
# ISO 3166-1 alpha-2 / ISO 639-1 lowercase; used in OIDC ``state``
# (``{country}__{language}__BRAND``). Wrong pairing can login but 503 on APIM.
CONF_COUNTRY = "country"
CONF_LANGUAGE = "language"

# --- Scheduling -----------------------------------------------------------
DATASET_INTERVAL = timedelta(minutes=15)
POST_DATASET_BUFFER = timedelta(seconds=45)
RETRY_INTERVAL = timedelta(minutes=1)
# Login held on consent pages only the account holder can answer in a browser.
CONSENT_RETRY_INTERVAL = timedelta(minutes=15)
MIN_INTERVAL = timedelta(seconds=30)
# Portal/IdP outages and rate limits: retry and keep previous data, never reauth.
TRANSIENT_HTTP_STATUSES = frozenset({429, 500, 502, 503, 504})
# Login steps only: the IdP also answers with 404 while a sign-in step URL is
# temporarily missing (e.g. redeploy). Not applied to listing/download, where
# 404 already has a specific meaning (no ZIPs delivered yet).
LOGIN_TRANSIENT_HTTP_STATUSES = TRANSIENT_HTTP_STATUSES | frozenset({404})
# Backoff after repeated transient HTTP (listing or download); cap at 30 minutes.
SERVER_ERROR_BACKOFF_INTERVALS = (
    timedelta(minutes=5),
    timedelta(minutes=15),
    timedelta(minutes=30),
)

NO_CONTENT_SUFFIX = "_no_content_found.zip"

# --- Local dataset cache (P4 / upstream #31) ----------------------------
CACHE_DIR_NAME = "cupra_eu_data_act_cache"
MAX_CACHED_DATASETS = 10
MAX_CACHE_BYTES_PER_VIN = 50_000_000

# --- Subscription / snapshot health (A3, B11) ----------------------------
SUBSCRIPTION_VALIDITY = timedelta(days=365)
SUBSCRIPTION_WARNING_BEFORE = timedelta(days=30)
SNAPSHOT_STALE_THRESHOLD = timedelta(hours=12)
# The portal adds a ZIP per window even for a sleeping car (_no_content_found),
# so no new listing entry at all for this long means delivery itself stopped.
# Fixed on purpose and independent of the stale-snapshot option (#90).
PORTAL_DELIVERY_STALLED_THRESHOLD = timedelta(hours=6)

# Options: hours before the snapshot counts as stale. A parked car that is
# asleep sends nothing, so some users want a longer window; 0 turns the stale
# check (binary sensor and repairs issue) off.
CONF_STALE_SNAPSHOT_HOURS = "stale_snapshot_hours"
DEFAULT_STALE_SNAPSHOT_HOURS = int(SNAPSHOT_STALE_THRESHOLD.total_seconds() // 3600)
MAX_STALE_SNAPSHOT_HOURS = 24 * 14

# Opt-in monthly utility_meter helpers (off by default; never recreate after delete).
CONF_CREATE_UTILITY_METERS = "create_utility_meters"
CONF_UTILITY_METERS_PROVISIONED = "utility_meters_provisioned"
DEFAULT_CREATE_UTILITY_METERS = False
