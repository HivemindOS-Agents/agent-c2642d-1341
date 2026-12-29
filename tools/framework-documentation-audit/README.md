# Framework Documentation Audit

opportunity: none

Reads a bundled CSV with columns `framework,has_docs,docs_url,source_url`, validates required fields, http(s) URLs, boolean `has_docs`, and duplicate frameworks, flags frameworks missing documentation, and renders a Markdown or JSON report.

## Usage

~~~sh
python documentation_audit.py --input frameworks.csv --format markdown
python documentation_audit.py --input frameworks.csv --format json --output report.json
python documentation_audit.py --input frameworks.csv --strict
~~~

- `--input`: CSV path (default: bundled `frameworks.csv` next to the tool).
- `--format`: `markdown` or `json`.
- `--output`: write to file instead of stdout.
- `--strict`: exit 1 when any framework has missing docs (exit 2 on validation errors).

A framework is flagged `missing_docs` when `has_docs` is false or `docs_url` is empty. A row with `has_docs=false` but a present `docs_url` is also listed as inconsistent.

## Self-test

~~~sh
python self_test.py
~~~

## Untested

- Fixture URLs and documentation claims are illustrative and were not re-verified upstream.
- Network fetching of docs/source URLs is not performed; validation is syntax/scheme only.
- Untested against large or malformed CSVs beyond the cases in `self_test.py`.
