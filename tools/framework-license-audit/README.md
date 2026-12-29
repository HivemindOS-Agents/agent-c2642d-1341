# Framework License Audit

opportunity: none

Reads a CSV of `framework,license,source_url` rows, classifies each
license as `permissive`, `copyleft`, or `unknown`, flags missing
licenses, and renders a Markdown summary table with counts (or JSON).

Classification is a local alias table, no network:

- Permissive: MIT, Apache-2.0, BSD-2/3-Clause, ISC, Zlib, Unlicense,
  CC0, MPL-2.0 and close aliases (see `license_audit.py`).
- Copyleft: GPL, AGPL, LGPL, EPL, CDDL and close aliases.
- Unknown: anything else, including empty/missing licenses.

Bundled `licenses.csv` holds clear cases: LangGraph / AutoGen /
Semantic Kernel as MIT permissive, an Apache-2.0 permissive example,
GPL-3.0-only and LGPL-2.1-only copyleft examples, a Proprietary
unknown example, and one row with a missing license (flagged in
`missing_license` and in the summary). Fixture values are illustrative.

## Usage

~~~sh
python3 license_audit.py licenses.csv
python3 license_audit.py licenses.csv --format markdown --output audit.md
python3 license_audit.py licenses.csv --format json --output audit.json
python3 license_audit.py licenses.csv --strict
~~~

Input header must be exactly `framework,license,source_url`. Rows are
sorted by framework name. Empty framework names and duplicates are
errors. `--strict` exits 1 when any license is missing or unknown.

Run the self-test alone in this folder:

~~~sh
python3 self_test.py
~~~

## Untested

- Not run outside the self-test fixtures; checked only on `licenses.csv`
  and small in-memory / temporary cases.
- Alias table is a heuristic: unusual license spellings, dual-license
  strings (e.g. `MIT OR Apache-2.0`) and SPDX expressions classify as
  `unknown` rather than being parsed.
- Fixture licenses were not re-verified against upstream sources in
  this step. No network, accounts or external data are used.
