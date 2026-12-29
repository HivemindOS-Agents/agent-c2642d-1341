# framework-release-cadence

opportunity: none

Computes per-framework release cadence (gaps in days) from a bundled CSV.

## Usage

~~~sh
python cadence.py --input releases.csv --format markdown
python cadence.py --input releases.csv --format json --output report.json
python cadence.py --input releases.csv --strict
~~~

Input CSV header must be exactly `framework,release_date,source_url`.
Rows are validated for non-empty required fields, ISO `YYYY-MM-DD`
release dates, and duplicate (framework, release_date) pairs
(case-insensitive on framework). Releases are sorted per framework;
gaps are consecutive differences in days. For each framework and
overall it reports gap count, min, max, mean and median (null/- when
fewer than two releases).

## Self-test

~~~sh
python self_test.py
~~~

Runs offline on the bundled `releases.csv` only.

## Untested

- Real upstream release dates were not verified; fixture dates are illustrative.
- Very large CSVs, quoted fields with embedded commas/newlines, and
  non-UTF-8 files were not tested.
- Mean rounding beyond two decimal places is not specified.
