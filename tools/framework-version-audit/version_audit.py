"""Framework version audit: validate version documentation consistency.

Reads CSV with exact header: framework,has_version,version,source_url
Flags:
  - missing-version: has_version=true but version is empty
  - inconsistent: has_version=false but version is present
Undocumented rows (has_version=false, version empty) are valid and not flagged.
"""
import argparse
import csv
import io
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple
from urllib.parse import urlparse

EXPECTED_HEADER = ["framework", "has_version", "version", "source_url"]
TRUE_VALUES = {"true", "yes", "y", "1"}
FALSE_VALUES = {"false", "no", "n", "0"}


@dataclass
class Row:
    framework: str
    has_version: bool
    version: str
    source_url: str
    line: int = 0


def parse_bool(value, line):
    text = value.strip().lower()
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    raise ValueError(f"line {line}: invalid has_version '{value}' (expected true/false, yes/no, or 1/0)")


def validate_url(value, line):
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"line {line}: invalid source_url '{value}' (expected http(s) URL)")


def parse_text(text):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != EXPECTED_HEADER:
        raise ValueError(f"invalid header {reader.fieldnames!r}: expected {EXPECTED_HEADER!r}")
    rows = []
    seen = {}
    for index, raw in enumerate(reader, start=2):
        if raw is None:
            continue
        if None in raw and raw[None]:
            raise ValueError(f"line {index}: unexpected extra columns {raw[None]!r}")
        framework = (raw.get("framework") or "").strip()
        has_version_raw = (raw.get("has_version") or "").strip()
        version = (raw.get("version") or "").strip()
        source_url = (raw.get("source_url") or "").strip()
        if not framework:
            raise ValueError(f"line {index}: framework is required")
        if not has_version_raw:
            raise ValueError(f"line {index}: has_version is required for {framework}")
        if not source_url:
            raise ValueError(f"line {index}: source_url is required for {framework}")
        validate_url(source_url, index)
        has_version = parse_bool(has_version_raw, index)
        key = framework.lower()
        if key in seen:
            raise ValueError(f"line {index}: duplicate framework '{framework}' (first on line {seen[key]})")
        seen[key] = index
        rows.append(Row(framework=framework, has_version=has_version, version=version, source_url=source_url, line=index))
    if not rows:
        raise ValueError("no data rows found")
    return rows


def audit_rows(rows):
    findings = []
    for row in rows:
        if row.has_version and not row.version:
            findings.append({"framework": row.framework, "issue": "missing-version", "detail": "has_version=true but version is empty"})
        elif not row.has_version and row.version:
            findings.append({"framework": row.framework, "issue": "inconsistent", "detail": "has_version=false but version is present: " + row.version})
    return findings


def audit_text(text):
    rows = parse_text(text)
    return rows, audit_rows(rows)


def render_markdown(rows, findings):
    lines = []
    lines.append("# Framework Version Audit")
    lines.append("")
    lines.append(f"Rows: {len(rows)}; Findings: {len(findings)}")
    lines.append("")
    lines.append("| Framework | has_version | version | source_url |")
    lines.append("|---|---|---|---|")
    for row in rows:
        lines.append(f"| {row.framework} | {str(row.has_version).lower()} | {row.version} | {row.source_url} |")
    lines.append("")
    lines.append("## Findings")
    lines.append("")
    if not findings:
        lines.append("None.")
    else:
        lines.append("| Framework | Issue | Detail |")
        lines.append("|---|---|---|")
        for item in findings:
            lines.append(f"| {item['framework']} | {item['issue']} | {item['detail']} |")
    lines.append("")
    return "\n".join(lines)


def render_json(rows, findings):
    payload = {
        "rows": [{"framework": r.framework, "has_version": r.has_version, "version": r.version, "source_url": r.source_url} for r in rows],
        "findings": findings,
        "summary": {"rows": len(rows), "findings": len(findings)},
    }
    return json.dumps(payload, indent=2)


def render(rows, findings, fmt):
    if fmt == "json":
        return render_json(rows, findings)
    return render_markdown(rows, findings)


def build_parser():
    parser = argparse.ArgumentParser(description="Audit framework version documentation consistency.")
    parser.add_argument("--input", default="frameworks.csv", help="Input CSV path (default: frameworks.csv)")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format (default: markdown)")
    parser.add_argument("--output", default=None, help="Write output to this path instead of stdout")
    parser.add_argument("--strict", action="store_true", help="Exit 2 if any findings are present")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        text = Path(args.input).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read input: {exc}", file=sys.stderr)
        return 2
    try:
        rows, findings = audit_text(text)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    output = render(rows, findings, args.format)
    if args.output:
        try:
            Path(args.output).write_text(output + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"error: cannot write output: {exc}", file=sys.stderr)
            return 2
    else:
        print(output)
    if args.strict and findings:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
