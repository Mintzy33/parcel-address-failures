# parcel-address-failures

A standardized taxonomy, JSON Schema, and synthetic benchmark suite for the 12 ways US street-address geocoders break on rural, unincorporated, and mountain-west properties.

Standard geocoders assume a numbered situs on a unique street inside a city. Outside city limits that assumption fails in repeatable ways: dual road names, vanity cities, multi-parcel ranches, vacant land with no assigned number, PO Boxes used as locations, lot-block and PLSS descriptions, stale assessor rolls, private drives, directional drift, parcels that cross boundaries, cabin-tract names, and duplicate street names across overlapping jurisdictions. Those misses are silent. A carrier, cat model, or property join can attach the wrong parcel, the wrong jurisdiction, or a post-office centroid and never raise an error.

This repository publishes the failure classes, a machine-readable schema, 72 fictional test cases, and TypeScript and Python harnesses so a data team can score an address normalizer or geocoder in about 30 seconds.

## The 12 failure modes

| ID | Failure mode | Severity |
| --- | --- | --- |
| FM-01 | County-road versus state-highway aliases | high |
| FM-02 | Vanity city versus USPS ZIP mismatch | high |
| FM-03 | Multi-parcel tracts under one situs label | critical |
| FM-04 | Unaddressed vacant and new-build parcels | critical |
| FM-05 | PO Box versus situs confusion | critical |
| FM-06 | Fractional and lot-block rural addressing | medium |
| FM-07 | Stale assessor roll lag | high |
| FM-08 | Private-drive and easement addressing | high |
| FM-09 | Directional and prefix drift | medium |
| FM-10 | Boundary-straddling parcels | critical |
| FM-11 | Unincorporated tract and cabin naming | medium |
| FM-12 | Duplicate street names across overlapping jurisdictions | high |

Each mode in [`taxonomy/failure-modes.json`](taxonomy/failure-modes.json) records symptoms, why naive geocoders fail, and a parcel-first resolution rule. The documents validate against Draft 2020-12 schemas in [`schema/`](schema/).

## What a case looks like

Every fixture is synthetic. Street numbers use the `91xxx` range, ZIPs use the unused `999xx` block, and parcel IDs use the `SYN-` prefix. Counties and place names are fictional.

```json
{
  "id": "SYN-FM01-01",
  "failure_mode_id": "FM-01",
  "address_strings": [
    "91014 County Road 18, Westmere, CO 99901",
    "91014 CO-18, Westmere, CO 99901"
  ],
  "county": "Westmere",
  "state": "CO",
  "expected_outcome": "resolved_to_parcels",
  "expected_parcel_ids": ["SYN-08-901-000014"],
  "resolution_notes": "County Road 18 and CO-18 are aliases for the same Westmere situs. Resolve to the parcel, not by street-token equality."
}
```

A case passes only when the adapter outcome and parcel-id set match the fixture. Street-level geocodes do not pass.

## 30-second quickstart

### TypeScript

```bash
cd ts
npm install
npm run bench
```

Validate schemas only:

```bash
npm run validate
```

### Python

```bash
python -m pip install -e "./py[dev]"
python -m parcel_address_failures bench
```

Validate schemas only:

```bash
python -m parcel_address_failures validate
```

Both CLIs accept `--json` for a machine-readable scorecard and `--verbose` for per-case failure notes.

## Sample benchmark output

The baseline `naive-string-normalizer` uppercases the first address string, strips punctuation, expands common abbreviations, and emits one street geocode. It does not resolve parcels. On this suite that is a clean miss across all 12 classes:

```
parcel-address-failures  adapter=naive-string-normalizer  cases=72

ID     Failure mode                                               N  Pass  Fail    Rate
----------------------------------------------------------------------------------------
FM-01  County-road versus state-highway aliases                   6     0     6    0.0%
FM-02  Vanity city versus USPS ZIP mismatch                       6     0     6    0.0%
FM-03  Multi-parcel tracts under one situs label                  6     0     6    0.0%
FM-04  Unaddressed vacant and new-build parcels                   6     0     6    0.0%
FM-05  PO Box versus situs confusion                              6     0     6    0.0%
FM-06  Fractional and lot-block rural addressing                  6     0     6    0.0%
FM-07  Stale assessor roll lag                                    6     0     6    0.0%
FM-08  Private-drive and easement addressing                      6     0     6    0.0%
FM-09  Directional and prefix drift                               6     0     6    0.0%
FM-10  Boundary-straddling parcels                                6     0     6    0.0%
FM-11  Unincorporated tract and cabin naming                      6     0     6    0.0%
FM-12  Duplicate street names across overlapping jurisdictions    6     0     6    0.0%
----------------------------------------------------------------------------------------
TOTAL                                                            72     0    72    0.0%
```

That baseline is intentional. A production matcher should beat it by returning parcel outcomes, rejecting mailing-only input, and refusing ambiguous duplicates.

## Plug in your own adapter

TypeScript adapters export `{ name, resolve(input) }`. Python adapters expose the same two members.

```bash
# TypeScript, after compiling your module to ESM
node ts/dist/src/cli.js bench --adapter ./my-adapter.js

# Python
python -m parcel_address_failures bench --adapter mypkg.adapters:ParcelFirstAdapter
```

See [`examples/`](examples/) for minimal stubs. The resolve input includes `address_strings`, `county`, `state`, and optional `context` such as ZIP, known APN, legal description, or superseded situs.

Expected outcomes:

- `resolved_to_parcels`
- `unresolved_unaddressed`
- `rejected_mailing_address`
- `ambiguous_needs_parcel_key`
- `stale_address_superseded`

Adapters may also return `street_geocode` or `unresolved`. Those outcomes never match a fixture.

## Repository layout

```
schema/                      Draft 2020-12 JSON Schemas
taxonomy/failure-modes.json  Canonical 12-class taxonomy
fixtures/synthetic-cases.json
ts/                          TypeScript harness, tests, naive adapter
py/                          Python harness, tests, naive adapter
examples/                    Minimal custom-adapter stubs
```

## Contributing

Keep the scope to taxonomy, schema, synthetic fixtures, and harnesses. Do not add real addresses, customer records, scrapers, or proprietary matching logic. New cases must stay fictional and must validate against the schemas. Details are in [`CONTRIBUTING.md`](CONTRIBUTING.md).

```bash
cd ts && npm ci && npm run typecheck && npm test && npm run validate
python -m pip install -e "./py[dev]"
python -m parcel_address_failures validate
pytest py/tests
```

## License

MIT. Copyright 2026 Alex Chicilo. See [`LICENSE`](LICENSE).

Background on why street addresses fail outside city limits: https://alexchicilo.com/notes/street-addresses-break-outside-city-limits
