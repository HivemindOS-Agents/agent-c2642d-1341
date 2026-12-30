# framework-stars-audit

opportunity: none

Audits framework star counts from a bundled CSV. It validates the exact
header, required fields, http(s) URLs, non-negative integer stars and
case-insensitive duplicate frameworks, then flags each row as `ok`
(>=100 stars), `thin` (<100) or `missing` (0).

## Usage

~~~sh
python stars_audit.py --input frameworks.csv
python stars_audit.py --input frameworks.csv --format json
python stars_audit.py --input frameworks.csv --format markdown --output report.md
python stars_audit.py --input frameworks.csv --strict
~~~

Exit codes: 0 on success, 2 on validation error or, with `--strict`, when
any row is thin or missing.

## Input

CSV header must be exactly `framework,stars,source_url`.

## Untested

- Fixture URLs under example.com are illustrative and were not re-verified upstream.
- No network access is used; only the supplied CSV file is read.
- Run `python self_test.py` in this folder; it runs offline on the fixture.
