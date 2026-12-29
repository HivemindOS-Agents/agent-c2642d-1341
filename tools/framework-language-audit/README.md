# Framework Language Audit

opportunity: none

Reads a CSV with columns `framework,language,source_url`, validates it, classifies each language into a family, flags missing languages, and renders a Markdown or JSON summary.

## Usage

~~~sh
python language_audit.py --input frameworks.csv --format markdown
python language_audit.py --input frameworks.csv --format json --output summary.json
python language_audit.py --input frameworks.csv --strict
~~~

- `--input` CSV path (default `frameworks.csv`)
- `--format` `markdown` (default) or `json`
- `--output` write to file instead of stdout
- `--strict` exit 1 when any framework is missing a language; validation errors exit 2

## Rules

- Header must be exactly `framework,language,source_url`.
- `framework` and `source_url` are required; `source_url` must be an http(s) URL.
- Duplicate framework names (case-insensitive) are rejected.
- Empty `language` is flagged `missing_language=true` with family `missing`, not an error.
- Families: Python -> `python`; JavaScript/TypeScript -> `javascript-typescript`; Java/Kotlin/Scala -> `jvm`; Go -> `go`; Rust -> `rust`; C/C++/C# -> `c-family`; Ruby -> `ruby`; PHP -> `php`; Swift -> `swift`; Dart -> `dart`; others -> `unknown`.

## Untested

- The bundled `frameworks.csv` is a small illustrative fixture; framework names, languages and URLs were not re-verified against upstream sources in this step.
- Only the family table above is supported; unlisted languages report `unknown`.
- Run `python self_test.py` in the tool folder; it needs no network or packages.
