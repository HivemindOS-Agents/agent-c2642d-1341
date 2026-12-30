# framework-forks-audit

opportunity: none

Offline audit of framework fork counts from a bundled CSV.

## What it does

Reads a CSV with exact header `framework,forks,source_url`, validates it, and flags:

- `ok`: forks >= 10
- `thin`: 1 <= forks < 10
- `missing`: forks == 0

Validation: exact header, all fields required, `source_url` must be http(s) with a host, `forks` must be a non-negative plain integer, framework names must be unique case-insensitively. All validation problems are reported together and the CLI exits 2.

## Usage

~~~sh
python3 forks_audit.py --input frameworks.csv
python3 forks_audit.py --input frameworks.csv --format json
python3 forks_audit.py --input frameworks.csv --format markdown --output report.md
python3 forks_audit.py --input frameworks.csv --strict
~~~

`--input` is required. `--format` is `markdown` (default) or `json`. `--output` writes to a file instead of stdout. `--strict` exits 2 when any row is flagged (thin or missing), after writing the report. Invalid input also exits 2.

Sample fixture: `frameworks.csv` covers ok (42, 100, 10), thin (3, 9) and missing (0) cases. Fixture URLs are illustrative (`example.com`) and were not verified upstream.

## Self-test

~~~sh
python3 self_test.py
~~~

Runs on the fixture and in-memory strings only; it does not delete files.

## Untested

- Not run against any real upstream fork counts; counts and URLs in the fixture are illustrative.
- CLI `--output` file writing is exercised only via stdout/strict paths in the self-test, not with a real output file check.
- Large CSV performance not measured.
