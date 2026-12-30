# framework-version-audit

opportunity: none

Offline validator for framework version documentation. It reads a CSV with
exact header `framework,has_version,version,source_url`, validates required
fields, http(s) `source_url` values, boolean `has_version` values
(true/false, yes/no, 1/0), and case-insensitive duplicate framework names.
It flags `missing-version` (has_version=true but version empty) and
`inconsistent` (has_version=false but version present). Undocumented rows
(has_version=false, version empty) are valid and not flagged.

## Usage

~~~sh
python version_audit.py --input frameworks.csv --format markdown
python version_audit.py --input frameworks.csv --format json --output report.json
python version_audit.py --input frameworks.csv --format markdown --strict
~~~

Exit codes: 0 success, 2 validation error, unreadable input, or, with
`--strict`, any findings present.

## Fixture

`frameworks.csv` contains documented cases (Django, Flask, Rails),
an undocumented case (UndocFramework), a missing-version case
(GhostFramework), and an inconsistent case (InconsistentFramework).
Fixture URLs are illustrative.

## Untested

- URLs were not re-verified upstream and may not resolve.
- CLI was not run against large or externally supplied CSV files.
- Behaviour beyond the documented header, boolean spellings, and flags
  above is untested.

## Self-test

~~~sh
python self_test.py
~~~
