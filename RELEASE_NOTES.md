# Release notes

## v0.7.0 — Login follows the portal IdP, clearer repairs, Raval and charge rate fixes

### Summary

Stable release of the `0.6.55` beta line. VW Group is moving brands to a new
identity service (`group.identity.vwgroup.io`). Audi, Škoda and Bentley are
already there, others may follow. The portal now starts their login with an
extra `nonce`, and the previous self built login URL left the password
accepted but no portal session created. Home Assistant then asked for reauth
with "Invalid email or password" even though the credentials were fine (#98).

This release also covers several consent pages after login (#96), a clearer
repair when the portal stops delivering data (#90), Cupra Raval battery and
range quirks (#91), charge rate unit flips on imperial cars (#95), and no
reauth when the IdP is only having an outage (#94).

Confirmed on beta.8 with Audi and Škoda accounts.

### Changes

- Login starts like the portal's own login button, so each brand gets the
  right identity service. Later brand moves should work without another
  update (#98).
- Fallback to the previous login URL if the portal cannot start the login.
- Consent pages are skipped on the new identity service as well.
- Several marketing consent pages in a row are skipped like the browser's
  "Not now" button. If the IdP still holds the login, the status shows
  Consent required with a repair, without starting reauth (#96).
- Separate repair when the portal stops delivering new datasets, with a
  softer notice for a parked car (#90).
- Cupra Raval: battery icon and range unit no longer flip wrongly (#91).
- Charge rate keeps a stable unit on imperial cars (#95).
- IdP outages and a callback without session cookie no longer trigger
  reauth; previous data is kept and the login is retried (#94, #98).
- Reload compatible with Home Assistant 2026.12 (#94).

### How to update

Marketplace / HACS → update to `0.7.0` (no beta toggle needed) → restart Home
Assistant. If an Audi, Škoda or Bentley entry is waiting for reauth, enter the
same credentials again or simply restart after updating.

## v0.6.55-beta.8 — Login works again for Audi, Škoda and Bentley (#98)

### Summary

Since 17 December VW Group is moving brands to a new identity service
(`group.identity.vwgroup.io`). Audi, Škoda and Bentley are already there,
the other brands may follow. The portal now starts their login with an extra
`nonce` and checks it in its callback. The integration built the login URL
itself for the old service, so the password was accepted but the portal never
created a session. Home Assistant then asked for reauth with "Invalid email or
password", even though the credentials were fine. A running session hid the
change until the next restart.

### Changes

- The login now starts exactly like the login button on the portal. The portal
  decides which identity service each brand uses, so later moves of other
  brands are picked up without an update.
- If the portal cannot start the login, the integration falls back to the
  previous login URL.
- Consent pages are also skipped on the new identity service.
- When the password was accepted but the portal still creates no session, the
  integration keeps the previous data and retries instead of asking for your
  password again.

### Tests

- Portal login start, unwrapping of the portal's redirect page, rejection of
  unknown hosts and the fallback are covered by mocked tests.
- Checked live for all seven brands up to the sign-in form, and a full login
  with a Cupra account.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.8`, restart Home
Assistant. If an Audi, Škoda or Bentley entry is waiting for reauth, enter the
same credentials again or simply restart after updating. Feedback in #98 is
very welcome, especially from Audi, Škoda and Bentley owners.

## v0.6.55-beta.7 — Login gets past several consent pages in a row (#96)

### Summary

Since 12 December the identity provider can show several marketing consent
pages after sign-in ("Keep up to date", "Get more with sense", consent for the
wholesaler). The integration skipped them with only `state` and `relayState`,
which the IdP answered with HTTP 500. That was treated as an outage, so the
login failed every 15 minutes until the pages were answered in a browser.

The "Not now" button of the consent page also sends the page's `mdKey`,
`mdLanguage` and one field per communication channel. Without the `mdKey` the
IdP cannot tell which of the queued pages is meant.

### Changes

- The skip now posts the same form as "Not now" in the browser, read from the
  page itself. Nothing is consented, optional channels stay off.
- Several consent pages in a row are skipped one after another (up to five).
- If the IdP still refuses, the integration no longer reports an outage. The
  status sensor shows **Consent required**, a repair explains how to answer
  the pages once in the portal ("Not now" is enough), and the login is retried
  every 15 minutes without starting reauth. Your password is not affected.
- Setup and reauth show the same hint instead of "cannot connect".

### Tests

- Three queued consent pages are skipped with the full browser form.
- HTTP 500 on the skip, a page shown again and more than five pages end in
  the consent hint, not in reauth.
- Coordinator keeps previous data, logs in once per cycle and backs off to
  15 minutes; the repair and the config flow error are covered.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.7`, restart Home
Assistant. If the login is stuck right now, it should get through on the next
attempt. If you still see the consent repair, a debug log of the login would
help a lot.

## v0.6.55-beta.6 — Cupra Raval range: unit decided by the labelled sibling value (#91)

### Summary

On the Raval the portal sends the generic "Value of the primary range" in km
but labels it `MILES` in every unit field (for example value 202 next to
`estimatedcruisingrangeprimary.value` 125 mi). Home Assistant then converted
the km number a second time and Electric range jumped. Choosing between the
unit fields cannot fix that, because none of them is right.

### Changes

- The unit of the generic primary range is now checked against
  `estimatedcruisingrangeprimary.value` and its unit. Whichever of km or miles
  makes both numbers match wins, with a small tolerance for rounding.
- If that reference is missing or the numbers do not match, the previous unit
  field logic applies unchanged.

### Tests

- 202 next to 125 mi with every unit set to `MILES` resolves to km.
- 125 next to 125 mi resolves to miles, 202 next to 202 km resolves to km.
- Unrelated values fall back to the labelled unit.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.6`, restart Home
Assistant.

## v0.6.55-beta.5 — Charge rate unit, no reauth on IdP outages, HA 2026.12 reload (#95, #94)

### Summary

On imperial cars the curated Charge rate fell back to the static `km/h` after
a restart or whenever the car was not charging, which made Home Assistant
raise a statistics unit repair every few hours (#95). A sign-in page without
any error code (identity provider outage) was treated as a wrong password and
started reauth (#94). Reauth and reconfigure also failed on Home Assistant
2026.12, which no longer allows a flow to reload an entry that has an update
listener.

### Changes

- Curated sensors with a runtime unit restore their last unit after a restart,
  so a first snapshot without the companion unit field no longer falls back to
  the static default.
- When the charge rate unit cannot be resolved, it follows `mileage.unit`
  (`mi/h` for cars that report miles) instead of `km/h`.
- Landing back on the sign-in or error page without an error code is handled
  as a transient portal error and keeps the last data instead of asking for
  the password again.
- Reauth and reconfigure only update the entry; the update listener schedules
  the reload when the login data changed.

### Tests

- Charge rate resolves `mi/h` from `mileage.unit` outside a charge and restores
  `mi/h` after a restart.
- IdP error page without error code raises a transient error, not reauth.
- Changing entry data through the update listener schedules exactly one reload.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.5`, restart Home
Assistant.

## v0.6.55-beta.4 — Cupra Raval range no longer flips when own unit is missing (#91)

### Summary

On Troon's Cupra Raval, Electric range still jumped between mi and km on
beta.3. The portal value is in km with its own bare `unit` field, but some
ZIPs omit that field while still sending `mileage.unit` as miles. Beta.3 then
fell back to mileage, labelled the km number as miles, and Home Assistant
showed the wrong figure (including during overnight charge).

### Changes

- Once `value_of_the_primary_range.unit` has been seen, later polls keep that
  unit even when the own field is missing. `range.unit` and `mileage.unit` are
  only used before the own field ever appears.
- Sticky unit confirmation counts once per coordinator snapshot, not on every
  property read, so HA re-reading the same poll cannot flip the unit early.

### Tests

- Raval sequence with own unit then mileage-only polls stays `km`, including
  three property reads per snapshot. Cars that only ever send
  `mileage.unit=MILES` still resolve to `mi`.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.4`, restart Home
Assistant. Electric range should stay steady in the car's unit; if anything
still looks off, the raw `unit` sensor next to "Value of the primary range"
or a redacted diagnostics export would help.

## v0.6.55-beta.3 — Cupra Raval range shown in the wrong unit (#91)

### Summary

Beta.2 kept the curated Electric range in one unit, but the wrong one on the
Cupra Raval. The generic range value (`Value of the primary range`) arrives in
km together with its own bare `unit` field, while `estimatedcruisingrangeprimary`
and `mileage` are in miles. Beta.2 took the unit from
`estimatedcruisingrangeprimary.unit`, so 111 km was labelled as 111 mi and
Home Assistant displayed 179.

### Changes

- The bare `unit` field documented as `DistanceUnit` is now recognised as the
  companion of the primary range value (`value_of_the_primary_range.unit`) and
  is tried first.
- `estimatedcruisingrangeprimary.unit` is no longer used for this sensor. It
  describes a different value. `range.unit` and `mileage.unit` stay as
  fallbacks.
- The sticky unit behaviour from beta.2 stays, so a snapshot without a unit
  field does not flip the unit.

### Tests

- Raval-shaped dataset with real dictionary keys: range in km next to
  mile fields stays `km`, and a later poll without any unit keeps it.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.3`, restart Home
Assistant. Electric range should match the car in your unit system.

## v0.6.55-beta.2 — Cupra Raval battery icon and range unit flip (#91)

### Summary

On Troon's new Cupra Raval (UK, miles) the curated battery icon stayed as a
static `mdi:battery` instead of following the charge level, and the curated
Electric range sensor flipped between mi and km while the raw estimated range
stayed in miles. Diagnostics confirmed dotted layout with
`estimatedcruisingrangeprimary.unit` and curated `value_of_the_primary_range`.

### Changes

- Remove static icon translations for `battery_state_report_soc` and
  `state_of_charge` so Home Assistant's `device_class: battery` level icons
  apply.
- Add `estimatedcruisingrangeprimary.unit` to the primary-range unit chain
  (before `mileage.unit`).
- When a later snapshot omits the companion unit field, keep the last or
  pending resolved unit instead of falling through to the static `km` default
  (which made imperial HA convert the unchanged number).

### Tests

- Offline coverage for the new unit field, silent-unit sticky behaviour, and
  range preference order. Pytest covers a Raval-style MILES then missing-unit
  poll for curated primary range.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.2`, restart Home
Assistant. Check that Battery uses level icons and Electric range stays in
miles on a UK Raval.

## v0.6.55-beta.1 — Separate “portal stopped delivering” repair, calmer stale notice (#90)

### Summary

A parked car keeps receiving fresh portal datasets that all contain the last
snapshot from its final trip. After 12 h the **No recent vehicle data** repair
appeared, and the only way to silence it (`Stale after (hours)` = 0) also hid
any warning if the portal itself stopped delivering. The two cases are now
split: the stale notice explains that a parked car is normal, and a new repair
watches the delivery on its own.

### Changes

- New repair **Portal stopped delivering datasets** when the dataset listing has
  had no new entry for 6 hours. Empty `_no_content_found` snapshots count as
  delivery, so a sleeping car never trips it. The threshold is fixed and does
  not depend on `Stale after (hours)`.
- The new repair stays quiet while `listing_failed` or `delivery_not_ready` is
  already shown, so repairs do not stack. It does cover an empty listing with
  cached data (for example an expired subscription), which previously raised
  no repair at all.
- **No recent vehicle data** keeps its logic, threshold and `WARNING` severity.
  Its text now says that old telemetry is normal while the car is parked and
  points to the options for cars that sleep for days.

### Tests

- Empty snapshots count as delivery; an empty listing keeps the last delivery
  time; the repair is raised and cleared, works with the stale check set to 0,
  and is not stacked on `listing_failed` / `delivery_not_ready`. Offline, API
  mock, brand and full pytest suites pass.

### How to try

HACS: enable **Show beta versions**, update to `0.6.55-beta.1`, restart Home
Assistant. No options need to change.

## v0.6.54 — Portal moved to eu-data-act.vwgroup-datahub.com (#87)

### Summary

Stable release of `0.6.54-beta.1`. On 16 Nov 2026 the VW Group EU Data Act
portal moved from `eu-data-act.drivesomethinggreater.com` to
`eu-data-act.vwgroup-datahub.com`. The old host only redirects, so API calls
returned HTTP 404 and the login callback was no longer recognised. Users saw
"Waiting for data", `listing_failed`, or a reauth prompt claiming wrong
credentials. This release also ships the gold quality-scale work and a 401
retry fix that landed on main before the beta.

### Changes

- `BASE_URL` (and with it the OIDC `redirect_uri`, callback check and all API
  paths) now points to `https://eu-data-act.vwgroup-datahub.com` (#87).
- README and docs link to the new portal host; FAQ link updated to a path that
  exists there.
- `async_list_datasets` reads the list response inside the `aiohttp` context
  before a 401 retry, so a reconnect no longer looks like a connection error
  (#84).
- Quality scale claimed as gold: coverage gate in CI, `icons.json`,
  `PARALLEL_UPDATES`, auth translations, Gold docs, and notification
  blueprints.

### Tests

- Brand and API coverage tests use the new host. Offline, API mock, brand and
  full pytest suites pass. Verified live with a CUPRA account (login, listing
  and download).

### How to update

Marketplace / HACS → update to `0.6.54` (no beta toggle needed) → restart Home
Assistant. If a reauth prompt appeared around the portal move, you can dismiss
it once the integration loads again; your credentials were fine.

## v0.6.54-beta.1 — Portal moved to eu-data-act.vwgroup-datahub.com (#87)

### Summary

On 16 Nov 2026 the VW Group EU Data Act portal moved from
`eu-data-act.drivesomethinggreater.com` to `eu-data-act.vwgroup-datahub.com`.
The old host only redirects, so the `proxy_api` calls returned HTTP 404 and the
login callback was no longer recognised. Users saw "Waiting for data",
`listing_failed`, or a reauth prompt claiming wrong credentials.

### Changes

- `BASE_URL` (and with it the OIDC `redirect_uri`, callback check and all API
  paths) now points to `https://eu-data-act.vwgroup-datahub.com` (#87).
- README and docs link to the new portal host; FAQ link updated to a path that
  exists there.

### Tests

- Brand and API coverage tests use the new host. Offline, API mock, brand and
  full pytest suites pass. Verified live with a CUPRA account (login, listing
  and download).

### How to try

HACS: enable **Show beta versions**, update to `0.6.54-beta.1`, restart Home
Assistant. If a reauth prompt appeared today, you can dismiss it once the
integration loads again; your credentials were fine.

## v0.6.53 — HACS review fixes, configurable stale threshold, lock invert

### Summary

Stable release of the `0.6.53` betas, plus a flat-format central-lock fix that
landed on main after beta.2. Utility meters are opt-in, entity-registry cleanup
runs once, diagnostics redact the VIN, the stale-snapshot threshold is
configurable, and flat `lock_state` matches the HA lock device class.

### Changes

- Monthly `utility_meter` helpers are opt-in (`create_utility_meters`, off by
  default). A helper the user deletes is not recreated.
- Entity-registry cleanup runs once via `async_migrate_entry` (config entry
  version 2). Registry `name` is never cleared.
- Diagnostics redact the VIN in download attempts, title, and nickname.
- Skip the “Waiting for first dataset” repairs issue when cached data already
  exists after reboot (#77).
- Stale-snapshot threshold is configurable under Configure (#81).
- Invert flat `lock_state` for the HA lock device class so locked cars show as
  locked (#83).
- README trimmed to a Marketplace landing page; FAQ, automations, and energy
  helpers moved to `docs/`. Installation uses the Marketplace My link.

### Tests

- Diagnostics, entity-migration, options-flow, utility-meter, issues, health
  and offline coverage updated. Offline, API mock, brand and full pytest suites
  pass.

### How to update

Marketplace / HACS → update to `0.6.53` (no beta toggle needed) → reload the
integration or restart Home Assistant. Existing utility meters keep working;
new ones only appear if you enable the option under Configure.

Addresses Frenck’s review on
[hacs/default#12742](https://github.com/hacs/default/pull/12742).

## v0.6.53-beta.2 — HACS default review: opt-in meters, one-time migration, VIN redaction

### Summary

Addresses Frenck’s review on the HACS default submission
([hacs/default#12742](https://github.com/hacs/default/pull/12742)):
integrations must not create helpers on their own, must not overwrite user
entity names/disables on every setup, and must not leak the VIN in diagnostics.

### Changes

- Monthly `utility_meter` helpers are opt-in (`create_utility_meters`, off by
  default). Each helper suffix is recorded after first provision so a helper
  the user deletes is not recreated.
- Entity-registry cleanup (legacy disables, `translation_key`) runs once via
  `async_migrate_entry` (config entry version 2). Registry `name` is never
  cleared; that remains the user’s override.
- Diagnostics redact the VIN in `last_download_attempts` (name and error), and
  in `config_entry.title` / `integration.nickname` when they contain the VIN.

### Tests

- Diagnostics, entity-migration, options-flow and utility-meter coverage
  updated. Offline, API mock, brand and full pytest suites pass.

### How to try

HACS: enable **Show beta versions**, update to `0.6.53-beta.2`, reload.
Existing utility meters keep working; new ones only appear if you enable the
option under Configure.

## v0.6.53-beta.1 — Don't stack “first dataset” repair on cached stale data (#77)

### Summary

After a Home Assistant reboot, a briefly empty portal listing could set
`waiting_for_portal_data` while the cache still held old vehicle values. That
raised a misleading **Waiting for first dataset** repairs issue next to the
correct **No recent vehicle data** one.

### Changes

- Skip the `waiting_for_portal_data` repairs issue when the coordinator already
  has data (cache or previous refresh). The status sensor still shows the label.
- `stale_snapshot` is unchanged and remains the right signal for old capture
  times.

### Tests

- Issues coverage for create / skip / clear of `waiting_for_portal_data`.
- Offline, API mock, brand and pytest suites pass.

### How to try

HACS: enable **Show beta versions**, update to `0.6.53-beta.1`, reload.

Addresses #77 (dual repairs after reboot).

## v0.6.52 — Marketing consent skip + stale snapshot detection (#76, #77)

### Summary

Stable release of the `0.6.51` / `0.6.52` betas. Login continues past the new
v2 marketing consent SPA (SEAT and similar), and portal ZIP replay no longer
looks “fresh” when the vehicle capture time is hours old.

### Changes

- Skip `/v2/login/ui/marketing-consent` via the SPA skip endpoint (#76).
- Snapshot age uses vehicle capture time (`car_captured_*`), then field
  `timestampUtc` — not ZIP `createdOn` (#77).
- Prefer fresher `timestampUtc` when `car_captured_*` is frozen.
- New diagnostic binary sensor **Snapshot stale** (`problem`, 12 h) plus
  repairs issue when age exceeds the threshold.

### Tests

- Offline, API mock, brand and pytest suites pass (covered in the betas).

### How to update

HACS → update to `0.6.52` (no beta toggle needed) → reload the integration
or restart Home Assistant.

## v0.6.52-beta.3 — Fresher timestampUtc beats frozen car_captured (#77)

### Summary

When a dataset still has a `car_captured_*` field that stopped moving, but
per-field `timestampUtc` values are newer, age tracking used the frozen
capture marker. Snapshot age, `snapshot_stale`, and `last_vehicle_update`
now take the newer of the two.

### Changes

- `latest_captured_time` / dataset `captured_at` use
  `max(car_captured_*, timestampUtc)`.
- Flat-only and capture-only payloads stay unchanged; ZIP `createdOn` still
  unused for age.

### Tests

- Offline and health coverage for frozen capture + fresher field stamps.
- Offline, API mock, brand and pytest suites pass.

### How to try

HACS: enable **Show beta versions**, update to `0.6.52-beta.3`, reload.

## v0.6.52-beta.2 — Flat/PHEV timestampUtc fallback for snapshot age (#77)

### Summary

On flat Cupra/PHEV payloads without `car_captured_time`, beta.1 left
`minutes_since_last_snapshot`, `snapshot_stale`, and `last_vehicle_update` as
`unknown` even though sensors already exposed per-field `timestampUtc` age.
This beta falls back to the newest field `timestampUtc` when no capture-time
field is present.

### Changes

- `latest_captured_time` and dataset `captured_at` prefer `car_captured_*`,
  then the newest per-field `timestampUtc`.
- ZIP `createdOn` stays unused for age (replay case from beta.1).

### Tests

- Offline and health coverage for flat timestampUtc-only payloads.
- Offline, API mock, brand and pytest suites pass.

### How to try

HACS: enable **Show beta versions**, update to `0.6.52-beta.2`, reload. With a
long lag, `snapshot_stale` should turn on and `minutes_since_last_snapshot` /
`last_vehicle_update` should match sensor `data_captured_at` age.

## v0.6.52-beta.1 — Flag stale snapshots during portal ZIP replay (#77)

### Summary

When the portal re-delivers old vehicle snapshots inside fresh ZIP files,
sensors still update and look current while `data_captured_at` is hours
behind. Age tracking and the stale-snapshot repairs issue used ZIP
`createdOn`, so they stayed quiet during that replay. This beta measures
age from vehicle capture time instead, and adds a diagnostic binary sensor
for automations.

### Changes

- `minutes_since_last_snapshot` and the `stale_snapshot` repairs issue use
  `car_captured_time` / dataset capture stamps only (not listing
  `createdOn`).
- New diagnostic binary sensor **Snapshot stale** (`problem` device class,
  12 h threshold) with age attributes for dashboards and automations.

### Tests

- Health tests cover fresh-ZIP / old-capture replay and the new binary.
- Offline, API mock, brand and pytest suites pass.

### How to try

In HACS, enable **Show beta versions** for this repository, then update to
`0.6.52-beta.1`, or install from this release page. Reload the integration
(or restart Home Assistant). With a long portal lag, check
`binary_sensor.*_snapshot_stale`, `sensor.*_minutes_since_last_snapshot`,
and Settings → System → Repairs.

## v0.6.51-beta.1 — Skip new marketing consent SPA (#76)

### Summary

SEAT (and likely other brands) now land on
`/v2/login/ui/marketing-consent` after Auth0 login. That page has no
`callback` query parameter, so the v0.6.47 skip never ran and login stopped
there. This beta posts to the SPA skip endpoint the same way the browser
Skip button does.

### Changes

- Detect `/login/ui/marketing-consent` and POST `relayState` / `state` to
  `…/marketing-consent/skip`.
- Keep the classic `/consent/marketing/` + `callback` GET path.

### Tests

- API mock covers v2 skip, loop guard, and missing query params.
- Offline, API mock, brand and pytest suites pass.

## v0.6.50 — Hassfest / HACS default submission prep

### Summary

Adds the HACS and hassfest GitHub Actions required to submit the
integration to `hacs/default`, and fixes validation findings so both
actions pass without ignores.

### Changes

- Add `.github/workflows/validate.yml` (HACS + hassfest).
- Sort `manifest.json` keys; declare `CONFIG_SCHEMA`.
- Normalize entity translation keys (camelCase / `__` → snake_case).
- Lowercase ALLCAPS enum **state** values used with `translation_key`
  so `strings.json` state maps pass hassfest.

### Breaking

Enum sensors that used an explicit `translation_key` now report
lowercase states (e.g. `auto_unlock_ac_off` instead of
`AUTO_UNLOCK_AC_OFF`). Update automations that match the old uppercase
states.

### Tests

- Offline, API mock and brand suites pass.
- Validate workflow: HACS + hassfest green.

## v0.6.49 — Auth0 Universal Login for CUPRA and SEAT (#71, #72)

### Summary

CUPRA and SEAT identity login moved from the classic VW `signin-service`
pages to Auth0 Universal Login at `/u/login`. The integration still expected
`hmac` / `_csrf` fields, so reauth failed (often shown as HTTP 400) even when
the same credentials worked in the EU Data Act portal.

### Fix

- Detect Auth0 `/u/login` and complete email + password in a single POST.
- Keep the classic two-step signin-service flow for other brands.
- Read Auth0 `data-error-code` so wrong credentials are reported clearly.

### Tests

- Offline coverage for Auth0 form parsing and error extraction.
- API mock covers a successful Auth0 login and wrong-password handling.
- Verified end-to-end against a live CUPRA account.
- Offline, API mock, brand and pytest suites pass.

## v0.6.48 — Alternate uint32 mileage sentinel (#70)

### Summary

The portal has started reporting mileage as `4294967294` (uint32 max minus
one) when there is no reading. That value sat one below the classic
`4294967295` sentinel, so it was treated as a real odometer. With mileage
preferring the highest value in a ZIP, the fake reading would win and spike
history.

### Fix

- Treat `4294967294` as a global numeric sentinel alongside `4294967295`.
- Sticky merge and `prefer_max_value` already skip sentinels; they now ignore
  this alternate value as well.

### Tests

- Offline coverage for `is_sentinel`, merge retention, and prefer-max with
  `4294967294`.
- Offline, API mock, brand and pytest suites pass.

## v0.6.47 — Skip optional marketing consent during login

### Summary

The identity provider sometimes inserts an optional marketing consent page
(`/consent/marketing/`) after the password step. Login stopped there. Consent
is not required: the page carries a `callback` URL, and login now follows it
with GET and finishes the portal session.

### Changes

- Detect `/consent/marketing/` and continue via the `callback` query parameter.
  That endpoint rejects POST.
- Only follow callbacks on `identity.vwgroup.io` or the EU Data Act portal.
- A second marketing page after the skip still fails the login.

### Tests

- API mock covers a successful skip, a repeated page, a missing callback, and
  an off-host callback.
- Offline, API mock, brand and pytest suites pass.

## v0.6.46 — Battery level no longer flips to the charge-start SoC

### Summary

On some cars the battery sensor kept jumping between the real SoC and an older
value (e.g. 71 % ↔ 81 %) without any new data from the car. The portal sends
several `battery_state_report.soc` slots, and some of them hold the **SoC at the
moment charging started**, not the current SoC. Those slots are now told apart
by their data dictionary description and no longer compete with the live
reading.

### Changes

- `battery_state_report.soc` slots described as *"State of Charging when
  charging is started"* are renamed to `battery_state_report.soc_at_charge_start`
  and are no longer picked for the **Battery** sensor.
- Dropped the per-position `car_captured_time` stamping introduced for #45.
  Comparing consecutive live ZIPs showed the portal shuffles the array on every
  export, so a marker's position says nothing about its neighbours. Every value
  field now carries the dataset's newest capture time again; genuine ties are
  still flagged via `ambiguous_reading`.

### Tests

- Offline tests cover the charge-start slot in both array orders and
  order-independent capture stamps.
- Offline, API mock, brand and pytest suites pass.
- Verified on live Home Assistant: the same ZIP that previously produced 81 %
  now yields 71 % (matching `battery_level_HV.value`), without
  `ambiguous_reading`.

## v0.6.45 — Stop OIDC redirects after callback

### Summary

Login now stops at the portal callback once the session cookie is set, instead
of following through to the localized CMS user page. Authentication success is
judged by the `access_token` cookie from `/services/callbacklogin`. The
browser-style User-Agent is replaced with `HA-VAG-EU-Data-Act/<version>`
(read from `manifest.json`). Thanks to @VWGroupDatahub for the PR (#61); the
same login-flow change is already in EVCC and ioBroker.vw-connect (see #62).

### Changes

- Follow login redirects manually and stop at `/services/callbacklogin`.
- Validate login via the `access_token` cookie; drop the post-login vehicles
  list probe.
- User-Agent is now `HA-VAG-EU-Data-Act/<manifest version>`.
- Tests cover redirect termination, missing callback cookie, and User-Agent
  format.

### Known portal issue

The portal operator reports a sporadic issue where a download may contain
**"No Content Found"** instead of vehicle data (#62). They are working on a
fix; no action is required from affected users. If a refresh looks empty or
fails oddly, try again later and update this integration if a newer version
is available.

### Tests

- Offline, API mock and brand test suites pass.

## v0.6.44 — Drop login priming request

### Summary

The login no longer sends a priming `GET` to the portal root page before
starting the OIDC flow. The portal operator reported millions of such requests
per day (used only as an "is the portal online" check) and confirmed that the
session cookies needed by the callback are set by the normal login redirect
chain, so the request is unnecessary.

### Changes

- **Removed login step 0** (`GET https://eu-data-act.drivesomethinggreater.com/`)
  from `EudaApiClient._do_login`. Thanks to @VWGroupDatahub for the PR (#60)
  and to the evcc project for verifying that login and dataset download work
  without it.
- `tools/test_login.py` no longer sends the priming request in `--dump` mode.

### Tests

- Offline, API mock and brand test suites pass.
- Verified on live Home Assistant after deploy: integration loads, manual
  refresh downloads the latest dataset, status `ok`, no auth errors.

## v0.6.43 — Login 404 resilience, hood/tailgate safety false alarms, leaner discovery

### Summary

Three resilience and data-quality fixes for the login flow and curated
sensors, found during a review of the login/discovery code paths.

### Fixes

- **Login HTTP 404 is now transient, not an auth failure.** The identity
  provider occasionally answers a login step with 404 (service redeploying /
  a step URL temporarily missing), same class of problem as the existing
  429/5xx handling. Previously this caused a misleading "could not parse the
  sign-in form" `AuthError` and an unnecessary reauth prompt. `const.py` gains
  a login-only `LOGIN_TRANSIENT_HTTP_STATUSES` set (`TRANSIENT_HTTP_STATUSES`
  stays unchanged for listing/download, where 404 already means "no ZIPs
  delivered yet").
- **Removed the `safe_state_tailgate` / `safe_state_front_engine_bonnet`
  curated binary sensors.** Unlike the door variants (`safe`=2 / `unsafe`=3),
  the data dictionary documents no "safe" value for tailgate/bonnet — only
  `unsafe(3)`/`invalid(1)` — so a closed hood or tailgate permanently reported
  a safety problem. Still available as disabled-by-default raw diagnostic
  sensors. Door `safe_state_*` sensors are unaffected.
- **Curated entities are now created only once a field holds a usable
  reading**, not merely once the field is present in a dataset. Fields for
  hardware the vehicle doesn't have (TPMS, sunroof, hood, …) otherwise become
  entities that can never hold a state. The existing per-refresh discovery
  listener still re-runs, so an entity appears as soon as a real reading
  shows up. Entities already registered from a previous version will show as
  unavailable until removed manually; this release does not prune the
  registry.

### Tests

- `_raise_login_failure` parametrized for HTTP 404 (transient) alongside the
  existing 429/401 cases.
- `CURATED_BINARY_FLAT` asserted to no longer contain the two removed safety
  sensors; door `safe_state_*` sensors asserted to remain.
- New `tests/test_entity_discovery.py`: a sentinel-only tyre-pressure /
  hood-state field creates no entity; a subsequent usable reading creates it
  via the existing discovery listener.

## v0.6.42 — Binary sensor for active charging (2026-09-14)

### Summary

Community request (ID.3): there was no simple on/off “is charging” entity,
only the curated enum `sensor.*_charge_state`. Automations had to compare VW
enums such as `CHARGE_STATE_CHARGING_HV_BATTERY`.

### Feature

- New curated `binary_sensor.*_charging` (device class `battery_charging`) for
  both dotted (BEV/ID.x) and flat (PHEV) layouts.
- **On** for active HV / conservation charging; **off** for ready, not ready,
  purpose reached, discharging, error, and scenario `*_OFF`.
- Power fallback (`charge_power` / `charging_power` > 0) when state is missing.
- Read-only: no charging switch (portal does not expose charge commands).

### Tests

- Offline checks for dotted/flat on/off cases, error exclusion, and power
  fallback.

## v0.6.41 — Normalize charge rate to per-hour units (#58) (2026-09-13)

### Summary

On MEB / ID.x the portal reports charge rate as `km/h` for AC and often
`km/min` for DC. Home Assistant stores the first unit in long-term statistics
and warns on every AC↔DC switch. Reported in
[#58](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/58).

### Fix

- Always expose a per-hour unit (`km/h` or `mi/h`) from
  `resolve_charge_rate_unit`, including when the portal sends `*/min`.
- Scale per-minute portal values by 60 via `scale_charge_rate_to_per_hour`
  for `battery_state_report.charge_rate` and `actual_charge_rate`.

### Tests

- Offline checks for `KM_PER_MIN` / `MILES_PER_MIN` resolution, value scaling,
  and AC then DC staying on `km/h`.

## v0.6.40 — Fix config flow 500 from locale Match validator (#57) (2026-09-03)

### Summary

Adding the integration (or opening reauth / reconfigure) failed with
`Config flow could not be loaded: 500 Internal Server Error` because the
country/language schema used `vol.Match`, which `voluptuous_serialize` cannot
convert to JSON for the frontend. Reported in
[#57](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/57).

### Fix

- Replace `vol.Match` with `vol.Length(min=2, max=2)` on `_LOCALE_CODE` so the
  schema serializes cleanly while still requiring a two-letter code.

## v0.6.39 — Fix reconfigure SyntaxError from #55 (2026-08-30)

### Summary

Hotfix for a `SyntaxError` in `async_step_reconfigure` introduced with the
portal country field in v0.6.38. The reconfigure form lost its
`country` / `language` assignment, so importing `config_flow` failed and the
HA harness CI job went red. Existing installs that only poll are unaffected;
opening reconfigure (or anything that imports the flow) needs this patch.

### Fix

- Restore `_normalize_locale(...)` when showing the reconfigure form defaults.

## v0.6.38 — IdP terms auto-accept, portal country, Spanish UI (2026-08-30)

### Summary

Login no longer dies on the identity provider's terms-and-conditions page,
setup can pick a two-letter portal country (so Spanish Cupra IDs use
`es__es__CUPRA` instead of the German default), and the UI has a full Spanish
translation. Reported in
[#55](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/55) and
[#56](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/56).

### Login (#55)

- When the IdP lands on `/terms-and-conditions` after credentials, the client
  POSTs the accept form (`_csrf`, `relayState`, `hmac`, `countryOfResidence`)
  and continues the redirect chain. Some accounts only see this interstitial
  on the scripted client, not in a real browser.
- Login requests send more browser-like headers (`Accept`, `Accept-Language`,
  `Origin`, `Referer`).
- If the terms page is still there after the accept POST, the error is
  explicit instead of looking like a bad password.

### Portal country / language (#55)

- Setup, reauth and reconfigure take a two-letter country code. Language
  defaults to the same code when left empty. That drives the OIDC `state`
  (`{country}__{language}__BRAND`) so metadata and dataset listing hit the
  right APIM locale (wrong pairing can log in but 503 on metadata).
- Existing German installs keep `de` / `de`. Change it later via reconfigure.
- `tools/test_login.py --brand cupra --country es …` does the same without
  editing source.

### Translations (#56)

- Full Spanish (`es`) strings for config flow, options, repairs and sensors.

### Tests

- Mocked terms accept POST continues login; a second terms landing stays
  `AuthError`.
- Config flow stores country/language; OIDC state follows those codes.

## v0.6.37 — Combined range no longer latches at 0 (#54) (2026-08-28)

### Summary

Fixes `Range (combined)` getting stuck at **0 km** after a one-off portal `0`
while `Range (primary)` and `Range (secondary)` keep updating. The sum fallback
added for PHEVs in v0.6.30 never ran because the retained `0` counted as a
usable reading. Reported in
[#54](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/54).

### Combined cruising range

- New `sum_fallback_reading()` in the data layer decides when the portal total
  can be trusted and when to reconstruct it from the per-engine components.
- The sum takes over when the combined field is empty, when the portal sends
  `0` but the components report real range, or when the combined value is a
  retained point from an older dataset while the components keep updating.
- A genuine empty tank **and** empty battery (`0` + `0` + `0`) is left alone.
- Freshness attributes (`source_dataset`, `data_captured_at`, `age_minutes`) now
  date the summed value from its components instead of the stale combined slot.

### Note for existing installs

- No reload needed: the value corrects itself on the next poll after updating.
- If you added a helper that sums the two component sensors, you can switch
  back to `Range (combined)` once this version is running.

### Tests

- Offline checks for every sum-fallback decision path (#30 / #54).
- Pytest reproduces the full merge chain: spurious `0`, then ten datasets with
  the field present but no `value` key → sensor reads the component sum.

## v0.6.36 — Don't reauth on portal HTTP 500/429 (2026-08-18)

### Summary

Stops the integration from asking you to sign in again when the VW Group
portal or identity provider returns a transient HTTP 500 or 429. Those are
outages, not invalid credentials. Reported in
[#52](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/52).

### Auth / polling

- Login-step HTTP 429/5xx (missing sign-in form, rejected landing page, …)
  now raise a retryable `ApiError` instead of `AuthError`, so Home Assistant
  does not start the reauth flow.
- Dataset listing and download treat HTTP 429 the same as 500/502/503/504:
  retry with backoff and keep the previous dataset.
- Real session expiry and bad credentials (HTTP 401/403, IdP sign-in page)
  still surface as `ConfigEntryAuthFailed`.

### Tests

- `_finish_login` 500/429 without a portal callback is `ApiError`; 401 stays
  `AuthError`.
- Coordinator listing 429 (and a 500 login-shaped `ApiError`) keeps previous
  data and does not raise `ConfigEntryAuthFailed`.

## v0.6.35 — SoC duplicate-slot freshness & refresh_now service fix (2026-08-01)

### Summary

Improves how `find_by_field` picks between duplicate value slots (SoC,
mileage, …) within a single portal ZIP, and fixes a bug that made the
`refresh_now` service always fail when called without a specific
`config_entry`.

### Data layer (#45)

Reported in
[#45](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/45): the battery
level sensor occasionally reverted to a stale reading (e.g. 71% → 50%)
because `Dataset.from_json` stamped every point with the single newest
`car_captured_time` found anywhere in the payload. When a ZIP carries several
report snapshots with different capture times, this made unrelated `soc`
slots look equally fresh, and the last one in the array won even when it was
genuinely older.

- `Dataset.from_json` now tracks the most recent `car_captured_time` seen
  *while walking the array*, so each point's freshness reflects the snapshot
  it actually followed, instead of the payload's global maximum. Points
  before the first marker still fall back to the dataset's newest capture
  moment (no regression for that edge case).
- Added `find_by_field_ambiguous()`: true when the freshest candidates for a
  field are tied on freshness but disagree on value. There is no reliable
  signal left to arbitrate such a case (the portal itself flattens
  conflicting snapshots without preserving order), so instead of guessing we
  surface it. Curated sensors now expose an `ambiguous_reading: true`
  attribute when this happens, rather than silently picking a value.
- This does not fully eliminate duplicate-slot conflicts within a single ZIP;
  that part is a portal-side data quality issue. It does resolve cases where
  one of the duplicates is verifiably older, and makes remaining true ties
  visible instead of hidden.

### Services

- Fixed `refresh_now` raising `AttributeError` whenever it was called without
  an explicit `config_entry` field: the code fell back to a
  `call.target.config_entry_id` attribute that `ServiceCall` has never
  exposed. The `config_entry` field already arrives via `call.data` (it's a
  plain schema field, not a HA target selector), so the fallback was dead
  code that only ever crashed.

### Tests

- Offline regression reproducing the #45 dataset: the duplicate slot preceded
  by an older `car_captured_time` marker is now correctly excluded, and the
  remaining genuine tie is flagged ambiguous instead of guessed.
- `prefer_max_value` (monotonic) fields are confirmed to never report
  ambiguity, since that ranking is deterministic by definition.
- `test_services.py` now passes; previously both `refresh_now` tests failed
  under a current Home Assistant core.

## v0.6.34 — Login landing resilience, ICE/Taigo sensors & timestamp diagnostics (2026-07-22)

### Summary

Login no longer fails when the portal's localized CMS landing page returns
HTTP 4xx/5xx after a successful OIDC callback (common for some country
locales). Adds curated sensors for ICE/Taigo-style camelCase fields. Diagnostics
and the **Last connected** sensor now expose raw portal timestamps to help
investigate timezone quirks such as
[#42](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/42).

### Auth

- Judge login success by whether the redirect chain passed
  `/services/callbacklogin`, not by the final landing page status.
- Clearer error when the IdP interrupts with a terms-and-conditions page.
- Cheap vehicles-list probe after login; only HTTP 401/403 fails auth.

### Sensors (ICE / Taigo)

- `inspectionDistance` — signed km until inspection (dotted + flat).
- `outsideTemperatureIndication` — outside air temperature in °C (dotted + flat).
- `boardnetBatteryVoltageIndication` — also curated for dotted-format datasets
  (was flat-only).

### Diagnostics (#42)

- Config-entry diagnostics include a `timestamps` block with the selected
  **Last connected** source, the original portal string (`raw_timestamp`),
  parsed UTC, plus raw `mileage` / `timestampUtc`, `car_captured_*`, and
  `instrument_cluster_time` values.
- **Last connected** entity attributes mirror that source/raw/parsed info.
- Dataset filenames in diagnostics redact the VIN (previously still visible).

After upgrading, download a fresh diagnostics dump from the integration if you
are helping with a timestamp issue. No options change is required.

## v0.6.33 — Setup without portal identifier (#40) (2026-07-06)

### Summary

Fixes setup failing with *Could not connect to the EU Data Act portal* after
login and vehicle selection when the portal has no active continuous data request
yet ([#40](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/40)).

Credentials and vehicle discovery were already fine; the config flow blocked on
a missing data-request **Identifier** and surfaced a misleading connect error
with no log lines.

### Config flow (#40)

- **Finish setup without Identifier** — the config entry is created; the
  coordinator waits with a clear *delivery not ready* / *waiting for portal data*
  status instead of aborting setup.
- **Setup logging** — metadata and login failures during setup are logged at
  warning/info level.

### Coordinator (#40)

- **Empty identifier** — on first refresh, re-fetch the Identifier from portal
  metadata before listing datasets; persist it when it appears.

### After upgrading

If setup previously failed at vehicle selection, add the integration again (or
update via HACS and retry). Complete the portal subscription (continuous
15-minute request, **All Data** preset) if you have not already — the integration
will pick up the Identifier automatically once the portal is ready.

### Tests

- Config-flow tests for entry creation without Identifier and after metadata
  errors.
- Coordinator tests for empty-Identifier refresh and `delivery_not_ready`.

---

## v0.6.32 — Flat PHEV charge power & charge rate scaling (#27) (2026-06-30)

### Summary

Fixes **Charge power** and **Charge rate** reading ten times too high on
flat-format PHEVs (e.g. VW Tayron, Passat) when the portal sends integers with
one implied decimal place
([#27](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/27)).

Examples from Tayron charging sessions: `charging_power: 99` → **9.9 kW** (not
99 kW); `actual_charge_rate: 740` with `km_per_h` → **74 km/h** (not 740 km/h).
Same encoding pattern as flat `charged_energy`, which already used a `/10`
transform.

### Flat PHEV scaling (#27)

- **`deci_kw_to_kw()`** — converts flat `charging_power` portal integers to kW.
- **`actual_charge_rate`** — same `/10` transform on the flat charge-rate sensor.
- **Dotted BEV unchanged** — `battery_state_report.charge_power` and
  `battery_state_report.charge_rate` still pass through as delivered.

### After upgrading

Reload the integration or restart Home Assistant. **Charge power** and **Charge
rate** should show sensible values on the next charging session.

### Tests

- Offline checks for `deci_kw_to_kw`, flat sensor transforms, and dotted charge
  power left unscaled.

---

## v0.6.31 — Flat remaining charging time for PHEV (#31) (2026-06-29)

### Summary

Fixes **Remaining charging time** staying **Unknown** on flat/PHEV vehicles
(e.g. VW Tayron) even when the portal JSON contains values like
`remaining_charging_time: 75`
([#31](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/31)).

The value was parsed correctly but hidden by an overly strict “actively
charging” gate that only recognised dotted BEV companion fields, not flat
`charging_state`.

### Remaining charging time (#31)

- **`charging_time_is_applicable()`** moved to `data.py` and extended for flat
  payloads: `charging_state` values `charging` / `conservationCharging` count as
  active; `off` / `completed` / etc. suppress the reading.
- **Fallback** now trusts the portal value when no explicit inactive signal was
  found (instead of requiring all companion fields to be absent).
- Dotted BEV behaviour unchanged: scenario `_OFF` and charge power ≤ 0 still
  hide the sensor.

### After upgrading

Reload the integration or restart Home Assistant. **Remaining charging time**
should show minutes during the next charging session when the portal sends the
field.

### Tests

- Offline regression suite for Tayron-like flat payloads, zero power, dotted
  BEV charging, and scenario OFF.

---

## v0.6.30 — Distance registry sync after portal data (#11) (2026-06-29)

### Summary

Follow-up for miles vehicles still showing **km** after v0.6.29
([#11](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/11)). The sensor
logic was correct, but Home Assistant locked the static default `km` into the
entity registry during setup — **before** the first dataset arrived — and kept
overriding the resolved native unit afterwards.

### Distance registry sync (#11)

- **`async_sync_distance_registry_units()`** runs on every coordinator update
  once portal data is present. When a companion `*.unit` field maps to `mi` or
  `km`, the entity registry is updated to match (and stale
  `sensor.private.suggested_unit_of_measurement` overrides are cleared).
- **Silent datasets** (no `mileage.unit` / `range.unit`) are left alone so
  kilometre vehicles keep the default `km` label.
- Removed the ineffective setup-time blind `km → None` migration from
  v0.6.29; registry fixes are now data-driven only.

### After upgrading

Reload the integration or restart Home Assistant. Miles vehicles should show
`mi` on the next coordinator refresh after upgrade.

### Tests

- Offline: `resolve_curated_distance_unit()` and first-poll sensor unit path.
- Harness: `distance_registry_unit_fix()` decision table and no blind setup
  migration.

---

## v0.6.29 — Distance unit resolution for miles vehicles (#11) (2026-06-28)

### Summary

Fixes mileage and range sensors showing **km** on vehicles whose portal
dataset reports **`mileage.unit = MILES`** (e.g. UK ID.4), even though the
odometer value itself is already in miles
([#11](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/11)).

The integration never converted values — only the **unit label** was wrong.

### Distance unit resolution (#11)

- **First-poll adoption** for distance sensors: when `mileage.unit` /
  `range.unit` resolves to `mi` or `km`, that unit is shown immediately instead
  of falling back to the static default `km` while sticky confirmation is
  pending.
- **Entity registry migration** clears a stale `km` override on
  `mileage.value`, `range.value`, and `value_of_the_primary_range` so
  `native_unit_of_measurement` can drive the label again on upgraded installs.
- Charge-rate sticky unit behaviour is unchanged (still requires two consecutive
  polls to adopt a flip).

### Note for existing installs

- Reload the integration or restart Home Assistant after upgrading; the
  migration runs on startup.
- Vehicles that genuinely use kilometres are unaffected (default remains `km`
  when the portal omits a unit field or sends `KM` / `KILOMETERS`).

### Tests

- Offline regression: `mileage.unit = MILES` on the first poll resolves to `mi`,
  not the `km` fallback.
- Harness: registry migration clears stale `km` on dynamic distance sensors.

---

## v0.6.28 — Tyre pressure 0/1 sentinel for all families (#29) (2026-06-27)

### Summary

Widens the tyre-pressure validity filter from `tyre_pressure_actual_*` only to
all `tyre_pressure_*` families (actual, required, differential), per the vendor
data dictionary and community evidence in
[#29](https://github.com/TommiG1/HA_VAG-EU-Data-Act/pull/29).

### Tyre pressure (#14 / #29)

- **`0` / `1`** are now treated as unavailable on **required** and
  **differential** sensors too, not only actual readings.
- Fixes misleading **1 bar** on required/differential when the portal sends the
  invalid status code (common on indirect TPMS / no live reading).
- Reverts the v0.6.24 scope limit that kept `required` at raw `1` as a plausible
  1.0 bar — the data dictionary defines the same `0/1/valid(int)` encoding for
  all three families; scaled pressures arrive as e.g. `10` for 1.0 bar.

### Tests

- Offline sentinel check updated for `tyre_pressure_required_*`.

---

## v0.6.27 — Climate time, combined range & maintenance due dates (2026-06-27)

### Summary

Integrates community PRs from Pulpyyyy: flat **Remaining climate time** in
minutes ([#32](https://github.com/TommiG1/HA_VAG-EU-Data-Act/pull/32)),
**combined cruising range** fallback for PHEVs
([#30](https://github.com/TommiG1/HA_VAG-EU-Data-Act/pull/30)), and
**maintenance due date** sensors with preserved interval sign
([#35](https://github.com/TommiG1/HA_VAG-EU-Data-Act/pull/35)).

### Flat remaining climate time (#32)

- Flat PHEVs deliver `remaining_climatisation_time` as **minutes**, not seconds.
  The curated sensor now uses unit `min` without the dotted `duration_s`
  transform.
- Entity registry migration resets stale `s` → `min` overrides on existing
  `remaining_climate_time` entities.

### Combined cruising range (#30)

- When `cruising_range_combined` is empty but per-engine components are present,
  the sensor sums `cruising_range_primary_engine` +
  `cruising_range_secondary_engine`. A usable portal value always wins.

### Maintenance intervals (#35)

- Drops `abs()` on maintenance interval sensors so **negative = remaining**,
  **positive = overdue** (portal countdown semantics).
- Adds **Inspection due** and **Oil change due** timestamp sensors derived from
  the signed day countdown.
- Raw day counters are **disabled by default** in favour of the due-date
  sensors; distance counters stay enabled with raw sign.

### Note for existing installs

- **Remaining climate time:** reload the integration or reset the entity unit if
  it still shows seconds.
- **Maintenance day counters:** values flip from always-positive to signed;
  use the new due-date sensors for dashboards.

### Tests

- Offline checks for climate units, maintenance due-date math, and combined
  range fallback registration.
- Harness: corrupt-cache test cleans up disk cache to avoid cross-test leakage.

---

## v0.6.26 — Corrupt cache no longer blocks setup (#33) (2026-06-27)

### Summary

Fixes a startup crash when the newest local dataset ZIP is unreadable (truncated
download or portal error body saved as a `.zip`). Reported for a VW ID.3 after
HA restart ([#33](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/33)).

### Cache restore

- **`async_restore_from_cache`** now walks cached ZIPs newest-first, drops
  unreadable files, and tries the next older dataset instead of failing setup.
- Corrupt cache entries are **deleted** automatically with a warning in the log.

### Download path

- Portal ZIPs are **parsed before** they are written to the local cache, so
  invalid bytes never poison `/config/cupra_eu_data_act_cache/`.

### Tests

- Harness test `test_corrupt_cache_is_skipped_and_deleted_on_restore` covers the
  BadZipFile regression from #33.

---

## v0.6.25 — Passat PHEV flat charge rate (#27) (2026-06-25)

### Summary

Adds a curated **Charge rate** sensor for flat-format PHEVs (e.g. VW Passat,
Golf) that expose `actual_charge_rate` and `charge_rate_unit` instead of the
dotted `battery_state_report.*` fields ([#27](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/27)).
No scaling change — raw portal values are shown as delivered.

**Charge rate ≠ charge power.** For wallbox power in kW, use **Charge power**
(`charging_power` on flat PHEVs, `battery_state_report.charge_power` on
ID.x/MEB). Charge rate is range gained over time (km/h or mi/h).

### Flat PHEV charge rate (#27)

- **`actual_charge_rate`** — curated flat sensor with `mdi:speedometer`, unit
  resolved from companion `charge_rate_unit` (`km_per_h`, `miles_per_h`, etc.).
- **`resolve_charge_rate_unit`** — maps flat unit strings in addition to existing
  `CHARGE_RATE_UNIT_*` enums; `invalid` yields no unit.
- **Unit gating** — same invalid/unusable-reading rules as the dotted charge-rate
  sensor apply to `actual_charge_rate`.
- **Translations** — `actual_charge_rate` entity name in EN/DE/FR/IT/NL.

### Legacy helper: *Monthly electric consumption*

If you upgraded from **v0.6.22 or earlier**, you may still have a
`utility_meter` helper named *Monthly electric consumption*. The integration
**no longer creates** this helper (removed in v0.6.23,
[#24](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/24)) — it summed
driving-efficiency readings (`kWh/100km`) and produced meaningless monthly
totals.

- **Delete** the old helper under **Settings → Devices & services → Helpers**
  if it is still present.
- **Use instead:** *Monthly charged energy* (kWh) for monthly charging totals.

### Tests

- Offline checks for flat `actual_charge_rate` curation, flat unit resolution,
  and `CURATED_FIELDS` registration.

---

## v0.6.24 — Tyre-pressure curation, distance units & source_dataset (2026-06-20)

### Summary

Addresses the remaining sensor-mapping gaps from upstream
[mikrohard#33](https://github.com/mikrohard/hass-vw-eu-data-act/issues/33) and
completes per-entity provenance from
[mikrohard#31](https://github.com/mikrohard/hass-vw-eu-data-act/issues/31).

### Sensor mapping (#33)

- **`tyre_pressure_required_*`** (5 wheels) — curated as `bar` with
  `device_class: pressure` instead of the ambiguous portal unit
  `"10kPA / Bar / PSI/ kPA"`.
- **`tyre_pressure_differential_*`** — now also `bar` + `device_class: pressure`.
- **Zero-emission / range-gain distances** — `short_term_data_zero_emission_distance`,
  `short_term_data_range_gain_distance`, and long-term counterparts convert
  portal `100m` hectometers to **km** (÷10).
- Sentinel filtering for tyre validity codes (`0`/`1`) is limited to
  **`tyre_pressure_actual_*`** so required-pressure readings around 1.0 bar are
  not treated as invalid.

### Source dataset attribute (#31)

Every curated sensor, binary sensor, and raw diagnostic now exposes
**`source_dataset`** (portal ZIP filename) alongside the existing
`data_captured_at` / `age_minutes` freshness attributes. Populated on download
and cache restore.

### Tests

- Offline coverage for `hectometers_to_km`, curated field registration, required
  tyre-pressure sentinel behaviour, and `source_dataset` attributes.

---

## v0.6.23 — Remove incorrect monthly electric consumption helper (2026-06-19)

### Summary

Stops auto-creating the *Monthly electric consumption* `utility_meter` helper
([#24](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/24)). It was wired
to average driving-efficiency sensors (`kWh/100km`), so the helper reported the
wrong unit and meaningless totals. Use **Monthly charged energy** (kWh) for
monthly energy instead.

### Fix

- Removed the third auto-provisioned utility meter (sources were
  `long_term_data_average_electr_engine_consumption`,
  `short_term_data_average_electr_engine_consumption`, or
  `additional_consumptions.residual_consumption` — all `kWh/100km`).
- README note: delete any existing *Monthly electric consumption* helper
  manually; the integration no longer creates new ones.

---

## v0.6.22 — German charging labels & Terramar 12V voltage (2026-06-18)

### Summary

Renames three German entity display names that confused users testing a Cupra
Born ([#23](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/23)), and
exposes **12V boardnet battery voltage** for Terramar PHEV / flat-format
payloads ([#21](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/21)).
English and other languages are unchanged for the label renames. Entity IDs are
unchanged — only friendly names in the HA UI update after reload.

### Terramar 12V battery voltage (#21)

- Curated flat-field sensor for `boardnetBatteryVoltageIndication` (`device_class:
  voltage`, unit `V`, 2 decimal places).
- Appears only when the portal delivers the field (e.g. Cupra Terramar PHEV).

### German label changes

| translation_key | Old (DE) | New (DE) |
|-----------------|----------|----------|
| `battery_state_report_charge_bulk_threshold` | Bulk-Ladeschwelle | **Schwelle Langsamladung** |
| `battery_state_report_remaining_charging_time_bulk` | Restzeit bis Bulk | **Restzeit bis Langsamladung** |
| `immediate_action_state` | Ladeaktionsstatus | **Sofortlade-Status** |

- **Schwelle Langsamladung** — SOC % at which charging switches to the slower
  phase toward 100% (replaces VW-internal “bulk” jargon).
- **Sofortlade-Status** — active immediate-charging action; clearly distinct
  from **Lademodus** (*charge mode* setting).

---

## v0.6.21 — Per-sensor data freshness attributes (2026-06-18)

### Summary

Exposes when each curated and raw sensor reading was captured and how old it is,
so users can tell fresh vehicle data from stale portal snapshots without
comparing diagnostic sensors manually ([#22](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/22)).

### Entity attributes

Curated and raw (diagnostic) sensors now expose:

| Attribute | Meaning |
|-----------|---------|
| `data_captured_at` | Best-known capture time for the displayed value (ISO 8601) |
| `age_minutes` | Minutes between that capture time and now |
| `freshness_source` | `timestamp_utc`, `field_captured_time`, or `report_captured_time` |

Value fields such as `battery_state_report.soc` usually have no per-item
`timestampUtc`; their age comes from the report's `car_captured_time` stamped
onto the point in `Dataset.from_json`.

Distinct from HA entity `last_updated` (portal poll time) and from the global
`last_vehicle_update` / `dataset_generated` diagnostic sensors.

---

## v0.6.20 — Monotonic odometer & Terramar PHEV aliases (2026-06-17)

### Summary

Fixes **mileage reading low** when a single portal ZIP carries several
`mileage.value` slots from lagging report snapshots at the same capture time.
Also adds **Terramar PHEV** flat-field aliases so climate time, plug state, and
charge power resolve on those payloads.

v0.6.19 fixed cross-dataset freshness for value fields; this release closes the
remaining **intra-dataset** odometer case it left optional.

### Monotonic odometer

A single dataset can carry multiple `mileage.value` entries (e.g. `70876` vs
`70908` at the same `car_captured_time`). They tie on freshness, so
`find_by_field` fell back to last-in-ZIP — which can be the **lower** reading.

- Add `prefer_max_value` to `find_by_field`: for monotonic fields the largest
  numeric value wins; freshness and ZIP position only break exact-value ties.
- Add `monotonic` on the `mileage.value` / `mileage` curated sensors and
  thread it through the curated resolver in `sensor.py`.

The default `find_by_field` path is unchanged; only mileage uses
`prefer_max_value=True`.

Completes the integration-side odometer part of
[mikrohard#24](https://github.com/mikrohard/hass-vw-eu-data-act/issues/24).

### Terramar PHEV flat fields (#18)

- Alias `remaining_climatisation_time` → `remaining_climate_time`
- Alias `charging_plug1_connectionstate` → `plug_state`
- Expose flat `charging_power` as **Charge power**
- Use `charging_power` when detecting active charge on PHEV payloads

### Tests

- Offline regression: two `mileage.value` slots in one dataset — default picks
  last-in-ZIP, `prefer_max_value=True` picks the highest.
- Terramar alias and `charging_power` curated-sensor coverage.

---

## v0.6.19 — SoC/mileage freshness guard fix (2026-06-17)

### Summary

Fixes **battery level (SoC) oscillation** and **mileage regression** when the
portal delivers duplicate field slots or when the coordinator falls back to an
older dataset after a download failure.

Value fields such as `battery_state_report.soc` and `mileage.value` carry no
per-item `timestampUtc`. The existing freshness guard in `merge_data_points` and
the ranking in `find_by_field` therefore did nothing for exactly the fields
users report — stale readings could win by ZIP byte order or overwrite fresher
state on fallback.

### Change

- Stamp each `DataPoint` with the dataset's `car_captured_time` during
  `Dataset.from_json`.
- `_datapoint_freshness` falls back to that dataset-level timestamp when a point
  has no per-item timestamp.

No call-site changes. Fields that already expose `timestampUtc` behave as before.

Fixes [#15](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/15) (integration-side
part of [mikrohard#24](https://github.com/mikrohard/hass-vw-eu-data-act/issues/24)).

**Scope:** This addresses cross-dataset regression/oscillation and duplicate-key
selection. It does **not** reorder conflicting snapshots **within** a single ZIP
(portal-side). Two SoC slots at the same capture time may still tie on freshness;
a follow-up `prefer_max_value` hardening for mileage/SoC remains optional.

### Tests

- Offline regression: `from_json` stamps `captured_at` on value points.
- Older fallback dataset does not regress SoC (no per-item timestamp).
- Fresher dataset's SoC wins among lingering duplicate keys in the merged store.

---

## v0.6.18 — Tyre pressure validity fix (2026-06-16)

### Summary

Fixes curated tyre-pressure sensors showing **1 bar** when the portal reports
no valid per-wheel reading.

### Tyre pressure validity codes

VW `tyre_pressure_*` fields encode validity, not pressure directly:

- `0` = unsupported
- `1` = invalid
- any other integer = actual pressure reading

The integration now treats `0` and `1` as **unavailable** instead of displaying
them as bar values. Affected sensors include `tyre_pressure_actual_*` and
`tyre_pressure_differential_*`.

Addresses [#14](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/14).

**Note:** Per-wheel pressure is only available on vehicles with **direct TPMS**
(pressure sensors in the wheel valves). Many VAG cars use **indirect** monitoring
(RKA, via ABS wheel-speed sensors), which detects pressure loss but does not
expose individual bar/psi readings — in that case these sensors will correctly
stay unavailable.

### Tests

- Offline sentinel checks for tyre-pressure validity codes `0` and `1`.

---

## v0.6.17 — Cache restore, charging time fixes & HV battery label (2026-06-16)

### Summary

Restores vehicle data from the local ZIP cache after a Home Assistant restart or
when the portal listing fails, fixes the **`refresh_now`** service, and improves
remaining-charge-time sensors and duplicate-field handling.

### Cache restore on startup / portal outage

- After HA restart, the integration now loads the **newest local dataset ZIP**
  immediately so curated sensors keep their last-known values instead of showing
  **unavailable**.
- When portal listing or download fails but a cache exists, the coordinator
  serves cached data with status **`listing_failed`** instead of clearing all
  entities.

### Remaining charging time

- **Remaining charging time** and **Remaining time to bulk** now display in
  **minutes** (portal values are converted from seconds).
- Values are hidden when the car is not actively charging (e.g. charge power
  ≤ 0 or charging scenario OFF).
- Entity registry migration clears stale **`sensor.private`** unit overrides
  that forced seconds and sets the unit to **`min`**.

### HV battery level label

- Curated **`battery_level_HV.value`** now uses translation key
  **`hv_battery_level`** (e.g. **HV-Batteriestand** in German) so it no longer
  duplicates the generic **Battery** name from **`battery_state_report.soc`**.

### Duplicate field selection

- When the portal sends the same field multiple times without distinct
  timestamps, the integration now keeps the **last occurrence in the ZIP**
  (array order) instead of the smallest UUID key.

### Bug fix

- **`refresh_now`** service — fixed handler registration so Home Assistant can
  trigger an immediate portal refresh again.

### Tests

- Cache `read_latest` and coordinator restore-from-cache on HTTP 503.
- Updated duplicate-field and duration-transform offline checks.

---

## v0.6.16 — Timestamp labels & vehicle clock dedup (2026-06-15)

### Summary

Localized names for the dedicated timestamp sensors, consolidation of duplicate
**Vehicle clock** entities on Cupra/MEB cars, and curated PHEV flat-format
charging enums/binary sensors.

### Timestamp sensor localization

- **`last_vehicle_update`**, **`last_connected`**, and **`dataset_generated`**
  now have proper names in `de`, `en`, `fr`, `it`, and `nl` (no more generic
  “Timestamp” fallback in German).

Addresses [#12](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/12).

### Vehicle clock deduplication

Cupra/MEB payloads often expose both `instrument_cluster_time` and
`profile_state_report.instrument_cluster_time` with the same value, which
created duplicate curated sensors.

- Discovery prefers the dotted field when both are present; bare-only dotted
  cars still get a curated **Vehicle clock**.
- Registry migration disables legacy bare curated duplicates and old raw
  diagnostic copies when the dotted sensor exists.

### PHEV flat-format sensors

- Curated enum sensors: `charging_state`, `charging_mode`,
  `charging_reason_trigger`, `last_battery_charger_update_trigger`.
- Curated binary sensors with string encodings: window heating front/rear,
  charging LED, energy flow, plug state, central lock.
- Localized names and enum state labels in all supported languages.

### Tests

- Entity migration coverage for instrument-cluster dedup.
- Offline checks for PHEV flat binary/enum registration and string decoders.

---

## v0.6.15 — Last charge sensor state class (2026-06-14)

### Summary

Fixes a Home Assistant 2026.6 warning for the **Last charge** sensor
(`last_charge_kwh`): `device_class: energy` combined with
`state_class: measurement` is no longer valid.

### Bug fix

- **`last_charge_kwh`** — removed `device_class: energy`; keeps `kWh` unit,
  `measurement` state class, and existing delta logic (kWh from the last
  charging session). Same pattern as **Battery energy**.

Fixes [#10](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/10).

---

## v0.6.14 — Primary range distance units (2026-06-13)

### Summary

Fixes hardcoded **km** on the `value_of_the_primary_range` electric-range sensor
(Cupra/MEB datasets that expose a generic portal `value` field). Units are now
resolved from companion portal fields — important for UK vehicles reporting
range in **miles**.

### Distance unit resolution

- **`value_of_the_primary_range`** (curated + raw diagnostic) inherits units via
  fallback chain: `range.unit` → `mileage.unit` →
  `battery_state_report.cruising_ranges.*.unit` → default `km`.
- New helpers: `resolve_distance_unit_from_companion_fields()`,
  `resolve_primary_range_unit()`, and `CuratedSensor.unit_fields` for ordered
  fallbacks.
- **`mileage.value`** / **`range.value`** behaviour unchanged (still use their
  dedicated `*.unit` fields).

### Bug fix

- **Raw diagnostic sensors** no longer crash entity setup with
  `AttributeError` when `native_unit_of_measurement` was never set (e.g.
  enum/string raw fields).

### Tests

- Offline coverage for primary-range unit resolution (mileage.unit, range.unit,
  cruising_ranges fallback).

---

## v0.6.13 — Data dictionary V5.0 (2026-06-12)

### Summary

Bundled `data_dictionary.json` regenerated from the latest portal dictionary
**DataDictionary_V5.0_Continuous Data.pdf** (document version 1.0.5,
2026-02-25).

### Changes

- **1142** data points (+1 vs. previous bundle): new OBD MIL field
  (`OBD_MIL_XIX_OBD_04_XIX_HCP5_CAN03`).
- Provenance recorded in `data_dictionary_meta.json`.
- Regenerate locally: `python tools/parse_dictionary.py <PDF_PATH>`.

---

## v0.6.12 — Cupra dotted field mappings (2026-06-12)

### Summary

Curated sensors for additional ID.x / Cupra fields seen in live cache ZIPs
(upstream #2, iterative P7).

### New curated entities

- **`profile_state_report.instrument_cluster_time`** — vehicle clock (same as
  flat `instrument_cluster_time`; shares translation).
- **`battery_level_HV.value`** — HV battery level (%).
- **`open`** (binary) — vehicle open status from bare `open` boolean field.

### Tests

- Fixture `tests/fixtures/cupra_dotted_uncurated_sample.json` and offline
  coverage check.

---

## v0.6.11 — Portal backoff and listing status (2026-06-12)

### Summary

Clearer integration status when the portal listing API fails and slower retries
after repeated upstream 5xx errors (upstream #17, #25).

### Portal robustness

- New status **`listing_failed`** when dataset listing fails (HTTP 5xx or other
  non-400 errors) — distinct from **`waiting_for_portal_data`** (empty but
  successful listing).
- **`consecutive_server_errors`** counter with exponential backoff: next retry
  after 5 → 15 → 30 minutes (cap). Resets on a successful dataset load.
- Status sensor and diagnostics expose `consecutive_server_errors` and
  `next_retry_minutes`. Repairs issue **`listing_failed`** links to the portal.

---

## v0.6.10 — Disable legacy meta/raw entities (2026-06-12)

### Summary

Existing portal metadata raw sensors and the legacy **Last telemetry** curated
entity are now disabled in the entity registry on upgrade — not only blocked
for new installs (P6 follow-up).

### Registry migration

- Disables legacy `{vin}_car_captured_time` (use **Last vehicle update**).
- Disables existing raw diagnostic entities whose field name matches the
  metadata blocklist (`message_id`, `report_type`, `timestamp`,
  `car_captured_utc_timestamp`, `car_captured_time`, and dotted variants).
- Bare `timestamp` is blocked; curated `mileage.value.timestamp` is not.

Reload the integration once after updating to apply the migration.

---

## v0.6.9 — Timestamp entity consolidation (2026-06-12)

### Summary

Fewer duplicate timestamp and metadata sensors (upstream #23). Dedicated
diagnostic sensors cover the same information without per-report raw copies.

### Removed curated duplicates

- `car_captured_time` (Last telemetry) — use **Last vehicle update**
  (`last_vehicle_update`).
- `mileage.value.timestamp` (Last connected legacy) — use **Last connected**
  (`last_connected`).

`instrument_cluster_time` (vehicle clock) is unchanged.

### Metadata field blocklist

- Raw diagnostic sensors are no longer created for portal metadata fields
  (`message_id`, `report_type`, `car_captured_time`, and dotted variants).
- `field_coverage` / **Uncurated fields count** excludes these intentionally
  omitted fields.

### Registry migration

- Legacy curated `car_captured_time` entities are disabled on upgrade.
- Existing `mileage.value.timestamp` / `mileage.timestamp` entities continue to
  migrate to `last_connected`.

---

## v0.6.8 — Timestamp-aware ordering (2026-06-12)

### Summary

Sensor history no longer jumps backwards when the portal delivers duplicate
fields or an older fallback dataset (upstream #24).

### Freshest reading wins

- `find_by_field` prefers the **freshest** matching data point (by its own
  `timestampUtc` / captured time) instead of an arbitrary `min(key)`. When no
  timestamps distinguish duplicates it still falls back to the stable
  `min(key)` choice, so sensors don't flip-flop.
- `merge_data_points` no longer regresses a usable value with an *older* one:
  after a download failure that falls back to a previous dataset, a stale
  snapshot can't overwrite fresher coordinator state.

### Tests

- Offline tests for freshest-duplicate selection, stable fallback, and the
  merge freshness guard.

---

## v0.6.7 — Local ZIP cache (2026-06-12)

### Summary

Downloaded portal ZIP files are cached locally for debugging and support
(upstream #31 part 2).

### Local dataset cache

- Successful downloads are stored under
  `config/cupra_eu_data_act_cache/<hash>/` (VIN is hashed — not in the path).
- Keeps the last **10** ZIPs per vehicle, max **50 MB** per vehicle; oldest
  files are removed automatically.
- **Integration status** attributes and diagnostics list cached filenames,
  sizes, and timestamps.

### API

- `async_download_dataset_raw()` returns ZIP bytes; `parse_dataset_zip()` parses
  them (coordinator caches before parsing).

### Tests

- `tests/test_cache.py` — rotation, unsafe-name rejection, size cap.

---

## v0.6.6 — Portal docs, charge-rate units & dataset metadata (2026-06-12)

### Summary

Addresses upstream feedback on portal setup (#14, #22), charge-rate unit
flip-flopping (#30), and dataset traceability (#31 part 1).

### Portal documentation

- README and TESTING now recommend **All Data** (not Charging-only) for the
  15-minute continuous request.
- Limitations note: service targets EU(27) residents with EU(27)-registered
  vehicles; accounts outside the EU may get no data delivery.
- English setup/repair strings updated accordingly.

### Charge rate unit stability

- Curated sensors with dynamic units use `_sticky_unit()` — a new unit is
  adopted only after two consecutive polls with the same enum.
- For `battery_state_report.charge_rate`, unit changes are ignored when the
  charge-rate value itself is missing or a portal sentinel.

### Dataset metadata

- Coordinator tracks `latest_dataset_name` and the last five download attempts
  (success/failure, error, timestamp).
- **Integration status** sensor and config-entry diagnostics expose these fields
  for support without manual portal downloads.

### Tests

- Offline tests for sticky unit and charge-rate gating.
- Coordinator test for successful download metadata.

---

## v0.6.5 — Last-known values & last-connected fix (2026-06-12)

### Summary

Sensor values no longer regress when the portal delivers empty snapshots,
sentinel readings, or temporary API errors. The **Last connected** entity is
registered reliably and works on Cupra/MEB datasets that omit `timestampUtc`
on the mileage field.

### Last-known value retention

- **Coordinator merge** — new snapshots no longer overwrite good readings with
  portal sentinels or missing fields (`merge_data_points` / `is_usable_reading`).
- **`find_by_field`** — when duplicate field names exist, usable values are
  preferred over sentinel garbage.
- **Listing failures** — if data was loaded before, poll errors (including HTTP
  400 “delivery not ready”) keep the previous dataset instead of failing the
  update cycle.

Entity-level sticky semantics are unchanged; this release hardens the shared
coordinator state underneath.

### Last connected sensor

- Dedicated **`last_connected`** sensor, registered at setup (not discovery-only).
- **`last_connected_time()`** — uses the mileage timestamp when present, otherwise
  falls back to the newest car-captured time in the payload.
- **Registry migration** — legacy `unique_id`s (`mileage.value.timestamp` /
  `mileage.timestamp`) are renamed to `last_connected` *before* platforms load,
  so restored/orphan entities are adopted instead of staying unavailable.

### Tests

- Offline tests for merge, sentinel preference, and `last_connected_time` fallback.
- Coordinator tests for HTTP 400 with existing data and sentinel merge behaviour.

---

## v0.6.4 — Data freshness sensors & readable enum labels (2026-06-11)

### Summary

Clearer enum display, stricter timestamp sensor creation, and two diagnostic
sensors that separate vehicle freshness from portal delivery time.

### Readable enum values

Long VW enum strings (e.g. `CHARGE_STATE_CHARGING_HV_BATTERY`) are shortened for
display on raw diagnostic sensors and curated text fields without a dedicated
`translation_key`. Curated enum sensors with existing state translations are
unchanged.

### Data freshness diagnostics

| Entity | Purpose |
|--------|---------|
| `last_vehicle_update` | When the vehicle last reported to the backend (`car_captured_time` and variants) |
| `dataset_generated` | When the portal generated the currently loaded dataset ZIP |

`minutes_since_last_snapshot` and `last_snapshot_at` now consider all captured-time
field variants, not only flat `car_captured_time`.

### Timestamp curated sensors

`.timestamp` curated entities are created only when the base field carries a
real `timestampUtc` value — avoids forever-unknown sensors on datasets that
list the field name but omit the timestamp.

---

## v0.6.3 — Localization, health, energy & Lovelace hints (2026-06-11)

### Summary

Localized binary sensors, subscription and snapshot health monitoring, energy
helpers, and Lovelace entity guidance. Includes a startup fix for
`utility_meter` (`slugify` import).

### Binary sensors localized (Tier A1)

All ~40 curated binary sensors use `translation_key` + multilingual names
(de / en / fr / it / nl). Entity registry migration covers `binary_sensor`
domain entries.

### Portal health (Tier A3 + B11 + B12)

| Entity | Purpose |
|--------|---------|
| `days_until_subscription_expires` | Estimated days left on ~12-month portal subscription |
| `minutes_since_last_snapshot` | Age of last real vehicle telemetry |
| `uncurated_fields_count` | Count of dataset fields without curated mapping |

**Repairs issues:** `subscription_expiring_soon` (≤30 days), `stale_snapshot`
(>12h). Diagnostics download lists up to 20 uncurated field names.

### Energy (Tier A2 + B8)

- **`last_charge_kwh`** — kWh from the last charging session (delta of cumulative
  totals when `battery_state_report.charge_energy` or `charged_energy` is present)
- **Auto utility meters** — monthly helpers for charged energy, mileage, and
  electric consumption (created on first data if source sensors exist)

See README for Energy dashboard entity recommendations.

### Lovelace hints (Tier B9)

`dashboards/README.md` — which curated entities to add in your own dashboard
(no YAML templates; entity IDs differ per installation).

---

## v0.6.2 — Service schema compatibility fix (2026-06-11)

### Summary

Fixes a startup crash on Home Assistant versions that do not provide
`cv.config_entry_id`. The integration failed to import and could prevent
Home Assistant from starting when the custom component was installed.

### Fix

`cupra_eu_data_act.refresh_now` now validates the optional vehicle selector
with `cv.string`; the config entry is resolved and checked at runtime.

---

## v0.6.1 — Refresh button on device (2026-06-11)

### Summary

Adds a native **Button** entity on each vehicle device so users can trigger a
portal fetch from the device page — no need to open Developer Tools.

### New entity

| Entity | Action |
|--------|--------|
| **Refresh now** (`button.*`) | Queries the EU Data Act portal immediately |

Localized in de / en / fr / it / nl. Always available, even before the first
dataset arrives. Reload the integration once after updating to register the
new platform.

---

## v0.6.0 — Manual refresh service (2026-06-11)

### Summary

New service to poll the portal on demand instead of waiting for the next
scheduled coordinator interval (~15 minutes after the last snapshot).

### Service

`cupra_eu_data_act.refresh_now`

- Optional `config_entry` field to target one vehicle; omit to refresh all.
- Also callable with a device target in automations.
- Waits until the fetch completes (`async_refresh`).

---

## v0.5.5 — Entity registry migration import fix (2026-06-11)

### Summary

Fixes a circular import that prevented the integration from loading after
v0.5.4 (`entity_migration` imported `EudaConfigEntry` from `__init__.py`).

### Fix

`entity_migration.py` now uses `ConfigEntry` from Home Assistant directly,
matching `issues.py` and `diagnostics.py`.

---

## v0.5.4 — Curated sensor name display fix (2026-06-11)

### Summary

Fixes all curated sensors showing only the device nickname (e.g.
`All_Data_Cupra`) instead of translated names like **Battery** / **Batterie**.

### Cause & fix

Setting `_attr_name = None` tells Home Assistant to use the **device name only**
and skips `translation_key` lookup. Removed explicit `_attr_name = None` on
curated sensors; names now come from entity translations.

### Entity registry migration

Existing installations get `translation_key` and cleared custom names via
`entity_migration.py` on setup.

---

## v0.5.3 — All curated sensor names localized (2026-06-11)

### Summary

Every curated sensor now uses HA entity translations for its **name** in
de / en / fr / it / nl (88 translation keys covering all dotted and flat
curated fields). Enum sensors keep their localized state labels from v0.5.2.

Translation keys are derived automatically from the field name
(`mileage.value` → `mileage_value`) unless a shorter key is set explicitly
(e.g. `charge_state`).

Catalog: `tools/sensor_name_labels.py` — verify with
`python tools/verify_sensor_translations.py`, regenerate JSON with
`python tools/build_entity_translations.py`.

---

## v0.5.2 — Multilingual enum labels (2026-06-11)

### Summary

Enum and status sensors now use Home Assistant entity translations instead of
raw `SCREAMING_SNAKE_CASE` portal strings — shorter, localized labels in the
entity list (de / en / fr / it / nl).

### Translated sensors

Charge state, charge mode, charge type, charging scenario, immediate action
state, charge mode selection, max AC current, auto unlock AC, BCAM activation,
charging timer reachability, window heating, and integration status.

Catalog: `tools/entity_translation_catalog.py` — regenerate JSON with
`python tools/build_entity_translations.py`.

---

## v0.5.1 — Telemetry timestamps (2026-06-11)

### Summary

Curated timestamp sensors for portal capture time and the vehicle's
instrument-cluster clock — more reliable "when was the car last online" than
derived mileage timestamps.

### New sensors (dotted / ID.x format)

| Field | Entity | Notes |
|-------|--------|-------|
| `car_captured_time` | Last telemetry | ISO timestamp from the portal snapshot |
| `instrument_cluster_time` | Vehicle clock | Car-local time used for charging timers |

Values are parsed via new `iso_timestamp` transform (`parse_timestamp` in
`data.py`).

---

## v0.5.0 — Energy dashboard, Repairs & Diagnostics (2026-06-11)

### Summary

Fixes invalid energy sensor metadata so cumulative charging kWh can appear in
Home Assistant's Energy dashboard, surfaces portal delivery problems in the
native Repairs center, and adds a redacted diagnostics download for support.

### Energy dashboard compatibility
Sensors with `device_class: energy` must use `state_class: total_increasing`
(or `total`), not `measurement`. Battery level/capacity sensors
(`energy_contents.*`) no longer claim the `energy` device class — they report
instantaneous kWh content, not cumulative consumption.

Added curated flat-format sensor **`charged_energy`** (total energy charged,
`deci_kwh` transform, `total_increasing`) for PHEV/hybrid vehicles that expose
lifetime charging totals.

### Repairs issues for portal states
When the integration status is `delivery_not_ready`, `waiting_for_portal_data`,
or `empty_snapshots`, a clickable issue now appears under **Settings → Repairs**
with a link to the EU Data Act portal and setup guidance. Issues clear
automatically when data delivery succeeds.

### Diagnostics download
**Download diagnostics** on the config entry returns redacted JSON with
integration version, status, field coverage (curated vs uncurated), and latest
dataset metadata — no email, password, or VIN.

---

## v0.4.1 — Reauth flow, robust API errors, binary refactor (2026-06-11)

### Summary

Hardens the integration around session expiry and upstream flakiness, and
cleans up the binary-sensor decoding so each field declares how it encodes
on/off instead of being guessed by name. Inspired by
[mikrohard/hass-vw-eu-data-act PR #28](https://github.com/mikrohard/hass-vw-eu-data-act/pull/28),
adapted to this fork's multi-brand setup and non-blocking startup.

### Session expiry now triggers HA's reauth dialog
The coordinator used to swallow expired-session errors during the dataset
download as generic update failures, so the integration silently retried for
hours instead of asking you to log in again. `AuthError` is now caught
explicitly on both the listing and download paths and surfaces as
`ConfigEntryAuthFailed`, which is what Home Assistant uses to prompt for
re-authentication. The reauth step preserves your brand (Škoda, Cupra, …)
from the stored entry, so re-login goes to the right OIDC client.

### `ApiError` carries the HTTP status
HTTP failures used to be detected by grepping `"HTTP 500"` out of the
exception message — fragile and easy to break with rewording. `ApiError`
now has a typed `status` attribute, and the coordinator branches on
`status == 400` (subscription not yet active, surfaced as the existing
`delivery_not_ready` state) and `status in {500, 502, 503, 504}` (transient
upstream errors worth retrying / keeping the previous dataset). The
integration status sensor reports `delivery_not_ready` in this case so you
can see at a glance why no fresh data is arriving.

### Binary sensors: explicit encoding instead of name guessing
The 50-line if/elif chain in `binary_sensor.py` that decided how to read a
boolean from a field name (`parking_brake` vs `parking_lights` vs
`open_state` vs `locked_state` …) is gone. `CuratedBinary` now declares its
`encoding` (`open`, `onoff`, `lights`) and a single `decode_binary_state`
helper does the conversion. Same behavior as before, but adding a new
binary field is now one line and the decoding is fully unit-tested.

### HA 2026.8 compatibility
The coordinator now passes `config_entry=entry` to `DataUpdateCoordinator.__init__`.
The ContextVar-based fallback is deprecated and stops working in
Home Assistant 2026.8.

### Test coverage
New `tests/test_coordinator.py` and `tests/test_config_flow.py` use
`pytest-homeassistant-custom-component` to verify the reauth behavior end
to end with a real `hass` instance. The existing offline tests cover the
new `decode_binary_state`, `ApiError.status`, and the centralized
`find_by_field` helper. Both suites run in CI on every push and PR. See
[`tests/README.md`](tests/README.md) for how to run them locally.

---

## v0.4.0 — Data quality, hybrid coverage, non-blocking setup (2026-06-11)

### Summary

Addresses the open beta feedback at
[issues #1–#6](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues): the
integration now filters portal sentinel values (e.g. uint32-max mileage),
discovers new entities as fields appear without a reload, sets up immediately
without blocking on the first portal dataset, and adds curated entities for
PHEV/hybrid vehicles like the Cupra Formentor.

### Sentinel values are no longer recorded
[issue #4](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/4),
[issue #6](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/6)

Some portal fields use out-of-band integer sentinels to mean "no reading"
(`4294967295` mileage, `65535` charging time left, `-1` charging time). These
spikes used to land in long-term history. They are now dropped before the
sticky/last-known-value layer: the entity keeps showing the last good value
instead of recording the garbage one.

Filtered globally for all numeric fields:

- `65535` (uint16 max)
- `2147483647` (int32 max)
- `4294967295` (uint32 max)

Filtered for known fields where `-1` cannot be valid:

- `remaining_charging_time` (flat) and `remaining_charging_time_*` (dotted)
- `remaining_charging_time_target_soc`

### New entities appear without a reload
[issue #3](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/3)

The platform setup previously created entities **once** from the first
dataset, so fields that appeared in later refreshes never got an entity
without a reload. A coordinator listener now compares the present fields
on every refresh and adds the missing curated/raw entities incrementally.

### Non-blocking setup with status sensor
[issue #1](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/1)

`async_setup_entry` no longer blocks on the first portal dataset. The entry
loads immediately with a device that has a single diagnostic sensor:

- **Integration status** — values: `starting`, `waiting_for_portal_data`,
  `empty_snapshots`, `ok`. Attributes include `empty_snapshot_count` and
  `latest_dataset_captured_at`.

Dataset-derived entities appear via the discovery listener as soon as the
first real ZIP is downloaded (typically 15–60 minutes after subscribing).

### Cupra Formentor Hybrid / PHEV coverage
[issue #2](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/2)

Flat-format PHEV vehicles previously landed in disabled raw diagnostics
because the curated registry was BEV-focused. Added:

| Field | Entity |
|-------|--------|
| `state_of_charge` | Battery (%) |
| `remaining_charging_time` | Remaining charging time (min) |

### Electric trip-statistics consumption
[issue #5](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/5)

The dictionary lists `long_term_data_average_electr_engine_consumption` and
its short-term sibling with unit `kwH/1000km`. New curated entities convert
this to standard `kWh/100km` (mirrors the fuel-consumption transform):

| Field | Entity |
|-------|--------|
| `long_term_data_average_electr_engine_consumption` | Avg electric consumption (long) |
| `short_term_data_average_electr_engine_consumption` | Avg electric consumption (short) |

### Technical changes

- `data.is_sentinel(value, field_name)` and `entity.EudaEntity._filtered()`
  share a single sentinel policy across curated and raw sensors
- `coordinator.status_label` + `empty_snapshot_count` track what the diagnostic
  sensor surfaces
- `EudaCoordinator.async_add_listener` is now used by both platforms for
  incremental entity discovery; format detection is pinned after the first
  non-empty refresh
- `electr_consumption_kwh_per_1000km_to_kwh_per_100km()` transform mirrors
  the fuel-consumption one

### Upgrade notes

- Reload the integration or restart Home Assistant after updating
- A new `Integration status` diagnostic sensor will appear on every vehicle
- Previously-broken mileage history entries (uint32-max spikes) are still
  in the recorder DB; they can be removed with the developer-tools state-history
  cleanup if desired

---

## v0.3.0 — ID.x sensors & clearer setup messages (2026-06-11)

### Summary

Expands curated entity coverage for ID.x/MEB vehicles (Cupra, Škoda Enyaq, VW ID.,
Audi, etc.) and improves the experience while waiting for the first portal dataset.
Setup no longer shows a cryptic English-only message — users get a detailed,
translated explanation that login succeeded and what to check on the portal.

Addresses common beta feedback such as
[issue #1](https://github.com/TommiG1/HA_VAG-EU-Data-Act/issues/1) (integration
stuck waiting for first data with an Enyaq).

### New curated sensors (ID.x / dotted datasets)

| Field | Entity |
|-------|--------|
| `outdoor_temperature` | Outside temperature (°C) |
| `energy_contents.current_energy_content.physical_value` | Battery energy (kWh) |
| `energy_contents.maximal_energy_content.physical_value` | Battery capacity (kWh) |
| `battery_care_mode.charge_bcam_threshold` | BCAM charge threshold (%) |
| `charging_state_report.error_code` | Charging error code |
| `additional_consumptions.residual_consumption` | Residual consumption |
| `additional_consumptions.interior_climatization_consumption` | Climate consumption |
| `slope_consumption_values.ascent_slope_consumption.physical_value` | Uphill consumption |
| `slope_consumption_values.descent_slope_consumption.physical_value` | Downhill consumption |
| `settings.auto_unlock_ac` | Auto unlock AC |
| `setting.bcam_activation` | BCAM activation |
| `profile_state_report.next_charging_timer_information.target_reachability` | Charging timer reachability |
| `value` (normalized) | Electric range (km) |

Energy content values are converted from deci-kWh (portal format, e.g. `496` → `49.6 kWh`).

### New binary sensors (ID.x)

- `parking_light_left` / `parking_light_right`
- All seven `charge_mode_selection_options.*` flags (immediate charging, timer
  charging, home storage, etc.)

### Clearer “waiting for portal data” messages

Three distinct, **translated** `ConfigEntryNotReady` messages replace the old
generic English string:

1. **`waiting_for_portal_data`** — no real ZIPs yet
2. **`waiting_for_portal_data_empty_snapshots`** — only `_no_content_found` files
   (subscription active, car sent no telemetry yet)
3. **`delivery_not_ready`** — HTTP 400, backend not ready after new subscription

Each message explains that **login succeeded**, lists portal checklist items,
mentions typical wait times, and tells users **not to remove and re-add** the
integration (HA retries automatically).

### Translations

Exception messages and existing config-flow strings are now available in:

- English (`en`)
- German (`de`)
- French (`fr`)
- Italian (`it`)
- Dutch (`nl`)

Other UI languages fall back to English.

### Technical changes

- `normalize_field_name()` maps generic portal `value` fields to
  `value_of_the_primary_range` when the dictionary description indicates primary range
- `deci_kwh_to_kwh()` transform for `energy_contents.*.physical_value`
- `EudaUpdateNotReady` exception maps coordinator state to HA translation keys

### Upgrade notes

- Reload the integration or restart Home Assistant after updating
- New entities appear automatically when the corresponding fields are present in
  portal datasets; no reconfiguration required
- Existing installs waiting for first data will show the new messages on the next
  setup retry

### Tester checklist

```bash
.venv/bin/python tests/test_offline.py
.venv/bin/python tools/test_login.py --brand skoda you@example.com 'secret'
```

| `test_login.py` exit | Meaning |
|----------------------|---------|
| `0` | End-to-end OK with real data |
| `2` | Login OK, waiting for portal ZIPs (new messages explain this) |
| `1` | Error — check brand and credentials |

---

## v0.2.0 — Multi-brand support (2026-06-10)

### Summary

All major VW Group brands on the EU Data Act portal are now supported in one
integration. Select your brand during setup — OIDC login uses the correct
`client_id` and state for each marque.

### Supported brands

- Volkswagen (passenger cars)
- Volkswagen Commercial Vehicles
- Audi
- Škoda
- SEAT
- Cupra
- Bentley

### Changes

- Brand selector in config flow (`CONF_BRAND` stored per vehicle)
- `brands.py` registry with per-brand OIDC parameters (from evcc / ioBroker, MIT)
- Device `manufacturer` reflects selected brand
- `tools/test_login.py --brand <slug>` and `--list-brands` for testers
- [TESTING.md](TESTING.md) guide for beta testers
- Display name renamed to **VW Group EU Data Act** (domain `cupra_eu_data_act` unchanged for compatibility)

### Upgrade notes

- Existing Cupra installs without `brand` in config default to **Cupra**
- Re-add the integration to change brand, or edit `core.config_entries` manually

### Tester checklist

```bash
.venv/bin/python tools/test_login.py --list-brands
.venv/bin/python tools/test_login.py --brand <your-brand> email password
```

Report results via GitHub issues — see [TESTING.md](TESTING.md).

---

## v0.1.2 — Initial public beta (2026-06-10)

First public release of the Cupra EU Data Act Home Assistant integration.

### Summary

This integration connects Home Assistant to the official Volkswagen Group EU Data
Act portal for Cupra vehicles. It provides read-only sensors (battery, charging,
range, mileage, lock state, and more) with roughly 15-minute update intervals.

### What's included

- **Config flow** — sign in with Cupra ID, select vehicle, automatic identifier detection
- **Curated sensors** — battery SoC, target SoC, charge power/rate, range, mileage,
  charge state/mode, temperatures, last-connected timestamp, and more
- **Binary sensors** — vehicle locked, parking brake
- **Diagnostic sensors** — optional raw data points from the official VW data dictionary
- **Adaptive polling** — refresh interval aligned with portal dataset delivery (~15 min)
- **German translations** — config flow strings in `de.json`
- **Offline test suite** — parsing, ZIP extraction, login HTML helpers, API response handling
- **CI workflow** — GitHub Actions runs tests on push and pull requests
- **Smoke-test tool** — `tools/test_login.py` for live portal verification outside HA

### Setup behaviour

- On first load, if no dataset with real content is available yet, the integration
  raises `ConfigEntryNotReady` and retries automatically instead of failing with a
  permanent setup error.
- HTTP **404** on the dataset list endpoint (no ZIPs delivered yet) is treated as
  an empty list.
- **`_no_content_found.zip`** files (empty portal snapshots) are skipped; the
  integration waits for the next interval.
- If the portal subscription is recreated, the data-request **identifier** is
  refreshed automatically from the metadata endpoint.

### Portal requirements

Users must configure a **continuous 15-minute data request** on
[eu-data-act.drivesomethinggreater.com](https://eu-data-act.drivesomethinggreater.com/)
before adding the integration in Home Assistant.

### Known limitations

- **Read-only** — no climate control, charging commands, or other vehicle actions
- **~15 minute latency** — not suitable for real-time automations
- **Portal dependency** — if the VW portal delivers only empty snapshots, no sensors
  will appear until real telemetry is available; this is outside the integration's control
- **Beta quality** — tested with real portal login and dataset listing; community
  feedback on different Cupra models is welcome

### Verifying your installation

```bash
# Offline (no credentials)
.venv/bin/python tests/test_offline.py
.venv/bin/python tests/test_api_mock.py

# Live portal check
EUDA_EMAIL='you@example.com' EUDA_PASSWORD='secret' .venv/bin/python tools/test_login.py
```

| `test_login.py` exit code | Interpretation |
|---------------------------|----------------|
| `0` | Working — real vehicle data downloaded |
| `2` | Working — waiting for portal to deliver data |
| `1` | Error — check credentials or portal status |

### Installation

**HACS:** Add `https://github.com/TommiG1/HA_VAG-EU-Data-Act` as a custom
integration repository, install **Cupra EU Data Act**, restart Home Assistant.

**Manual:** Copy `custom_components/cupra_eu_data_act` to your `config/custom_components/`
folder and restart.

### Requirements

- Home Assistant 2024.12.0+
- Cupra ID account with an active EU Data Act data subscription

### Credits

Derived from [hass-vw-eu-data-act](https://github.com/mikrohard/hass-vw-eu-data-act)
(MIT) by Jernej Fijačko, adapted for Cupra OIDC and branding.

API behaviour informed by MIT-licensed projects [evcc](https://github.com/evcc-io/evcc)
and [ioBroker.vw-connect](https://github.com/TA2k/ioBroker.vw-connect).

---

## Upgrade notes

This is the first release. No upgrade path from a previous version.
