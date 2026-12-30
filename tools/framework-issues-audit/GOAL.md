# framework-issues-audit

Goal: audit a bundled CSV of framework open-issue counts offline, flagging frameworks with missing (0) or thin (1-9) issue bases compared with ok (>=10) bases.

## Input
CSV with exact header: framework,issues,source_url

Validation: exact header, required framework/issues/source_url, http(s) URLs, non-negative integer issues, no case-insensitive duplicate frameworks.

Flags: missing = 0 issues, thin = 1-9 issues, ok = 10 or more issues.

## Usage
python3 issues_audit.py --input frameworks.csv --format markdown
python3 issues_audit.py --input frameworks.csv --format json --output report.json
python3 issues_audit.py --input frameworks.csv --format markdown --strict

--strict exits non-zero on validation errors. Markdown is the default format.

## Files
- issues_audit.py: offline audit tool (stdlib only, no network).
- frameworks.csv: bundled sample covering ok/thin/missing cases; its source_url values are illustrative only.
- self_test.py: run with no arguments; checks the tool on the bundled fixture and in-memory data.
- README.md: pending next chunk (this GOAL.md carries the usage/untested notes until then).

## Untested / not confirmed
- Not run in this step; HivemindOS self-test run is pending.
- Fixture URLs were not verified upstream and no rows were fetched.
- Behaviour on malformed/oversized real-world CSVs beyond the tested validation cases is untested.
