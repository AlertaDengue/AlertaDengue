# Legacy alert-city API

The canonical legacy route is `GET /api/alertcity` **without a trailing slash**.
The current Django route also matches `/api/alertcity/` directly, so both
paths reach the same view without a redirect. Use the canonical path in
legacy clients. For new integrations, see the
[public v1 guide](public_rest_v1.md#alert-city-requests) for
[`/api/v1/alert-city/`](https://info.dengue.mat.br/api/v1/alert-city/).

## Request a bounded period

Supply all seven query parameters for a bounded export.

| Parameter | Type | Value |
| --- | --- | --- |
| `geocode` | integer | IBGE municipality code, e.g. `3304557` for Rio de Janeiro |
| `disease` | string | `dengue`, `chikungunya` or `zika` |
| `format` | string | `json` or `csv` |
| `ey_start`, `ey_end` | integers | First and last epidemiological years (four digits) |
| `ew_start`, `ew_end` | integers | Week number within each respective year, starting at 1 |

Both endpoints of the interval are inclusive. The server computes each
boundary as `year * 100 + week`. To select week 1 of 2026, send `ey_start=2026`
and `ew_start=1`. On v1, the same start is a single `ew_start=202601`.
Choose a week that exists in the corresponding epidemiological year.
Omitting `ew_end` invokes a compatibility path that returns up to three
recent rows. Avoid partial ranges.

These requests select the same single week:

```sh
curl -fsS 'https://info.dengue.mat.br/api/alertcity?geocode=3304557&disease=dengue&format=json&ew_start=1&ey_start=2026&ew_end=1&ey_end=2026'
```

```sh
curl -fsS 'https://info.dengue.mat.br/api/alertcity?geocode=3304557&disease=dengue&format=csv&ew_start=1&ey_start=2026&ew_end=1&ey_end=2026'
```

## Read the response

JSON is an array of records ordered by descending `SE`. Here is an excerpt
with selected fields from the example above. Values can change with revisions.

```json
[{"data_iniSE":1767484800000,"SE":202601,"casos":299,"municipio_nome":"Rio de Janeiro"}]
```

CSV is a download served as `text/plain` with a header row. The example's
`data_iniSE` appears as `2026-01-04` in CSV and as milliseconds since the Unix
epoch in JSON. Both formats retain legacy field names. The archived `tweet`
column is no longer returned. The view also drops `municipio_geocodigo`.
In contrast, a successful v1 JSON response wraps the array of records in a
`data` envelope and uses normalized field names. The top-level `meta` field
is optional.

## Troubleshooting

- **HTTP 200 with an error body**: check the payload even when curl succeeds.
  An unsupported disease with `format=json` can produce an object containing
  `error_message` instead of an array. Plain-text errors start with `[EE]`.
  Check the disease spelling, format and integer parameters.
- **HTTP 404**: check the path. The hyphenated `alert-city` belongs to v1.
- **HTTP 405**: use GET to read the endpoint.
- **Empty JSON array**: verify the municipality and the two year/week pairs.
  A combined v1 week in a legacy week field changes the calculated range.
