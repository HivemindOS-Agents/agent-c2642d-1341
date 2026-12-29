# Framework Maintenance Audit

opportunity: none

Reads a CSV of `framework,status,last_release_date,source_url` rows,
validates statuses and ISO dates, flags stale current frameworks
(status `current` with age over 365 days), and renders a Markdown
summary table (or JSON) sorted by age descending.

Rules (local only, no network):

- Header must be exactly `framework,status,last_release_date,source_url`.
- Status must be one of `current`, `maintenance`, `archived`,
  `deprecated` (case-insensitive, normalised to lower case).
- `last_release_date` must be a real calendar date in `YYYY-MM-DD`
  form and must not be after the `--as-of` date.
- Empty framework names, duplicates and missing `source_url` are errors.
- `age_days` is `as_of - last_release_date` in days; `stale` is true
  only when status is `current` and `age_days > 365`. Archived,
  maintenance and deprecated rows are never flagged stale.

Bundled `frameworks.csv` fixture, read at `--as-of 2026-01-01`, has one
stale current framework (LangGraph, 2024-11-01), two fresh current
frameworks, and archived/maintenance rows with old dates that are
correctly not flagged. Fixture values are illustrative.

## Usage

~~~sh
python3 maintenance_audit.py frameworks.csv --as-of 2026-01-01
python3 maintenance_audit.py frameworks.csv --as-of 2026-01-01 --format markdown --output audit.md
python3 maintenance_audit.py frameworks.csv --as-of 2026-01-01 --format json --output audit.json
python3 maintenance_audit.py frameworks.csv --as-of 2026-01-01 --strict
~~~

`--as-of` defaults to today. `--strict` exits 1 when any current
framework is stale.

Run the self-test alone in this folder:

~~~sh
python3 self_test.py
~~~

## Untested

- Not run outside the self-test fixtures; checked only on
  `frameworks.csv` and small in-memory / temporary cases.
- A 365-day threshold is a simple age rule, not a judgement about
  upstream maintenance activity; a framework can be stale by age
  yet still maintained, and vice versa.
- Fixture dates and statuses were not re-verified against upstream
  sources in this step. No network, accounts or external data are used.
