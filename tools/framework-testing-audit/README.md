# framework-testing-audit

opportunity: none

Reads a CSV of frameworks and flags missing or inconsistent testing information.

## Input

Exact header:

```text
framework,has_tests,test_framework,source_url
```

- `has_tests` must be boolean: true/false, 1/0, yes/no (case-insensitive).
- `source_url` must be an http(s) URL.
- `framework` and `source_url` are required; duplicate frameworks are rejected case-insensitively.
- Flags: `missing-tests` when `has_tests=false`; `inconsistent` when `has_tests=false` but `test_framework` is present.

## Usage

```sh
python testing_audit.py --input frameworks.csv --format markdown
python testing_audit.py --input frameworks.csv --format json --output out.json
python testing_audit.py --input frameworks.csv --format json --strict
```

`--strict` exits 1 if any entry has flags. Without `--output`, output goes to stdout.

## Self-test

```sh
python self_test.py
```

It checks parsing, flags, summary counts, Markdown/JSON rendering, CLI stdout, and validation errors on the bundled fixture only.

## Untested

- Not tested against live upstream framework data; fixture URLs are illustrative and were not re-verified.
- Not tested with very large CSV files, quoted multiline fields, or alternate boolean spellings beyond those listed.
- No network access is used.
