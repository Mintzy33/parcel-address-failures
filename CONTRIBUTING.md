# Contributing

This repository is a taxonomy, schema, and synthetic benchmark. Contributions should stay inside that scope.

## What belongs here

- Clarifications to a failure-mode definition that keep the 12-class structure stable
- Additional synthetic cases that use fictional street numbers, APNs, counties, and place names
- Harness fixes, adapter-interface improvements, and test coverage
- Documentation that helps a data team run the suite

## What does not belong here

- Real personal addresses, customer records, or production parcel extracts
- County scrapers, portal credentials, or proprietary matching logic
- Live geocoder API keys or vendor-specific production connectors

## Adding a synthetic case

1. Copy an existing case in `fixtures/synthetic-cases.json`.
2. Use an id of the form `SYN-FMxx-yy` that matches `failure_mode_id`.
3. Use street numbers in the `91xxx` range, ZIPs in the unused `999xx` block, and parcel IDs of the form `SYN-ss-ccc-nnnnnn`.
4. Keep every place name fictional.
5. Run schema validation and both test suites before opening a pull request.

## Running checks

```bash
cd ts && npm ci && npm run typecheck && npm test && npm run validate
python -m pip install -e "./py[dev]"
python -m parcel_address_failures validate
pytest py/tests
```

## Adapter contract

An adapter receives one case at a time: address strings, county, state, and optional context. It returns an outcome, parcel IDs, optional failure-mode id, confidence, normalized address, and notes. A case passes only when the outcome and parcel-id set match the fixture.

Do not use Unicode em dash characters in code, comments, JSON strings, or documentation.
