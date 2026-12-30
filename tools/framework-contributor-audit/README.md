# Framework Contributor Audit

opportunity: none

Validates a CSV of frameworks and their contributor counts, then flags
frameworks with missing (0) or thin (fewer than 10) contributor bases.

## Usage

~~~
python contributor_count.py --input frameworks.csv --format markdown
python contributor_count.py --input frameworks.csv --format json --output report.json
python contributor_count.py --input frameworks.csv --format markdown --strict
~~~

- `--input` (required): CSV file to audit.
- `--format`: `markdown` (default) or `json`.
- `--output`: write to this file; defaults to stdout.
- `--strict`: exit 2 when any row is flagged.

Exit codes: 0 on success, 2 on validation error or, with `--strict`, when
any row is flagged.

## Input format

The CSV header must be exactly:

~~~
framework,contributors,source_url
~~~

Rules enforced:

- `framework` and `source_url` are required; framework names must be
  unique, compared case-insensitively.
- `contributors` must be a non-negative integer.
- `source_url` must be an `http` or `https` URL.
- Rows with 0 contributors are flagged `missing-contributors`; rows with
  1-9 are flagged `thin-contributors`.

## Fixtures

`frameworks.csv` contains OK (42, 120), thin (5, 9) and missing (0) cases.
Its URLs are illustrative example.com addresses.

## Untested

- Not tested against live upstream data; fixture URLs were not re-verified.
- Only the bundled fixture and in-memory cases in `self_test.py` are covered.
- Threshold 10 is a fixed constant, not configurable.

## Self-test

~~~
python self_test.py
~~~
