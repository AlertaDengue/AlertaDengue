# Public REST API v1

The public REST v1 routes are `GET /api/v1/`, `GET /api/v1/alert-city/`,
`GET /api/v1/epi-year-week/`, and
`GET /api/v1/notifications/reduced.csv`. Their implementation package is
`api/v1/`. The root response identifies the public API, its `v1` version,
status, and an empty route map.

Public v1 endpoints use `AllowAny` only when their data is suitable for public
read-only access. Reusable response helpers return either
`{"data": ..., "meta": ...}` success payloads or
`{"detail": ..., "code": ...}` error payloads, with optional keys omitted.

Legacy public endpoints remain in place for compatibility. Future migrations
to public v1 will move one endpoint at a time, preserving explicit contracts
and normalized English `snake_case` response fields.

The JSON endpoints use the response helpers; the reduced-notification endpoint
intentionally remains CSV. Their legacy `/api/` routes remain available, while
`/api/internal/` stays separate and restricted.

## Alert-city requests

`GET /api/v1/alert-city/` returns weekly alert records for one municipality
and one disease. It is a public read-only endpoint and does not require
authentication.

### Query parameters

| Parameter | Required | Type | Description |
| --- | --- | --- | --- |
| `disease` | Yes | string | Disease to query; see the supported values below |
| `geocode` | Yes | integer | IBGE municipality geocode, for example `3304557` for Rio de Janeiro |
| `ew_start` | No | integer | First epidemiological week to include, in `YYYYWW` format |
| `ew_end` | No | integer | Last epidemiological week to include, in `YYYYWW` format |

Supported `disease` values are `dengue`, `chikungunya`, `chik` (an alias for
`chikungunya`), and `zika`. Values are matched case-insensitively.

Epidemiological weeks use the combined `YYYYWW` format: `202601` means
epidemiological week 01 of 2026. This differs from the legacy
[`/api/alertcity` API](legacy_alert_city.md), which takes the week and the epidemiological year as
separate parameters (for example `ew_start=1` together with `ey_start=2026`).
Do not pass a week-only value such as `1` to the v1 endpoint: `ew_start` and
`ew_end` are compared directly with the stored `YYYYWW` week, so a week-only
value does not select the intended period.

Both week bounds are inclusive, and either one may be omitted. There is no
pagination or limit parameter: omitting both bounds returns every available
week for the municipality and disease, so prefer a bounded range. Records are
returned in chronological order, oldest epidemiological week first. A valid
request with no matching records — for example an unknown `geocode`, or
`ew_start` after `ew_end` — returns HTTP 200 with an empty `data` list.

### Example request

The following bounded request returns dengue records for Rio de Janeiro
(`3304557`) for epidemiological weeks 01 to 04 of 2026:

```bash
curl -G "https://info.dengue.mat.br/api/v1/alert-city/" \
  --data-urlencode "disease=dengue" \
  --data-urlencode "geocode=3304557" \
  --data-urlencode "ew_start=202601" \
  --data-urlencode "ew_end=202604"
```

### Example response

A successful request returns HTTP 200 with the records in a `data` envelope:

```json
{
  "data": [
    {
      "epidemiological_week_start_date": "2026-01-04T00:00:00",
      "epidemiological_week": 202601,
      "estimated_cases": 10.5,
      "cases": 3,
      "municipality_geocode": 3304557,
      "municipality_name": "Rio de Janeiro",
      "alert_level": 2,
      "notifications_accumulated_year": null
    }
  ]
}
```

The record above is abbreviated for readability and its values are
illustrative; each record carries the fields listed in the response-field
table below, with `null` for values that are not available.

### Errors

Missing or invalid parameters return HTTP 400 with a `detail` message and the
`invalid_query` code. This covers a missing `disease` or `geocode`, a
non-integer `geocode`, `ew_start`, or `ew_end`, and an unsupported `disease`
value. For example, omitting `geocode` returns:

```json
{
  "detail": "'geocode'",
  "code": "invalid_query"
}
```

An unsupported disease returns the supported values in the message:

```json
{
  "detail": "Unsupported disease 'malaria'; supported values: dengue, chik, chikungunya, zika",
  "code": "invalid_query"
}
```

## Alert-city response fields

`GET /api/v1/alert-city/` returns `{"data": [...]}`. Each record includes only
the following normalized public v1 fields when available from the query result:

| Field | JSON type | Description |
| --- | --- | --- |
| `epidemiological_week_start_date` | string or null | Epidemiological-week start; currently an ISO datetime string, not date-only |
| `epidemiological_week` | integer or null | Epidemiological week |
| `estimated_cases` | number or null | Estimated cases |
| `estimated_cases_min` | number or null | Lower estimated-cases bound |
| `estimated_cases_max` | number or null | Upper estimated-cases bound |
| `cases` | integer or null | Reported cases |
| `municipality_geocode` | integer or null | Municipality geocode |
| `municipality_name` | string or null | Municipality name |
| `rt1_probability` | number or null | Rt probability indicator |
| `incidence_100k_probability` | number or null | Incidence-per-100k probability indicator |
| `locality_id` | integer or null | Locality identifier |
| `alert_level` | integer or null | Alert level |
| `id` | integer or null | Record identifier |
| `model_version` | string or null | Model version |
| `reproduction_number` | number or null | Reproduction number |
| `population` | integer or null | Population |
| `temperature_min` | number or null | Minimum temperature |
| `temperature_mean` | number or null | Mean temperature |
| `temperature_max` | number or null | Maximum temperature |
| `humidity_min` | number or null | Minimum humidity |
| `humidity_mean` | number or null | Mean humidity |
| `humidity_max` | number or null | Maximum humidity |
| `receptive` | integer or null | Receptivity indicator |
| `transmission` | integer or null | Transmission indicator |
| `incidence_level` | integer or null | Incidence level |
| `probable_cases` | integer or null | Probable cases |
| `estimated_probable_cases` | number or null | Estimated probable cases |
| `estimated_probable_cases_min` | number or null | Lower estimated-probable-cases bound |
| `estimated_probable_cases_max` | number or null | Upper estimated-probable-cases bound |
| `confirmed_cases` | integer or null | Confirmed cases |
| `notifications_accumulated_year` | integer or null | Notifications accumulated in the year |

`tweet` is not part of the public v1 contract. Fields outside the documented
contract are omitted. Fields in the contract with a missing, `NaN`, or `NaT`
source value may be returned as `null`. Physical database columns are unchanged;
normalization occurs in the dedicated public v1 alert-city service boundary.
That service reads the retained Municipio historical-alert tables through the
historical-alert service and unmanaged ORM adapters. The normalized public v1
response contract is unchanged, while legacy `/api/alertcity` remains on its
existing compatibility implementation. No physical database schema change was
introduced. `notifications_accumulated_year` remains in the public v1 contract,
but is `null` on the ORM-backed path because `notif_accum_year` is absent from
the retained Municipio historical-alert tables.
