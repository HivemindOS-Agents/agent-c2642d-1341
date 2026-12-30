import argparse
import csv
import json
import sys
from collections import Counter
from io import StringIO
from pathlib import Path
from urllib.parse import urlparse

EXPECTED_HEADER = ["framework", "contributors", "source_url"]
THIN_THRESHOLD = 10

def _validate_url(value, field, line_no):
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"line {line_no}: {field} must be an http(s) URL")
    return value

def _parse_contributors(value, line_no):
    text = value.strip()
    if not text or any(ch not in "0123456789" for ch in text):
        raise ValueError(f"line {line_no}: contributors must be a non-negative integer")
    return int(text)

def parse_csv(text):
    reader = csv.reader(StringIO(text))
    rows = list(reader)
    if not rows:
        raise ValueError("empty CSV: missing header")
    if rows[0] != EXPECTED_HEADER:
        raise ValueError(f"header must be exactly {','.join(EXPECTED_HEADER)}")
    records = []
    seen = {}
    for index, raw in enumerate(rows[1:], start=2):
        if not raw or all(not cell.strip() for cell in raw):
            continue
        if len(raw) != len(EXPECTED_HEADER):
            raise ValueError(f"line {index}: expected {len(EXPECTED_HEADER)} fields, got {len(raw)}")
        framework = raw[0].strip()
        contributors_raw = raw[1].strip()
        source_url = raw[2].strip()
        if not framework:
            raise ValueError(f"line {index}: framework is required")
        if not contributors_raw:
            raise ValueError(f"line {index}: contributors is required")
        if not source_url:
            raise ValueError(f"line {index}: source_url is required")
        _validate_url(source_url, "source_url", index)
        contributors = _parse_contributors(contributors_raw, index)
        key = framework.casefold()
        if key in seen:
            raise ValueError(f"line {index}: duplicate framework '{framework}' (first seen on line {seen[key]})")
        seen[key] = index
        records.append({"framework": framework, "contributors": contributors, "source_url": source_url, "line": index})
    if not records:
        raise ValueError("CSV contains no data rows")
    return records

def audit_records(records):
    audited = []
    for record in records:
        issues = []
        if record["contributors"] == 0:
            issues.append("missing-contributors")
        elif record["contributors"] < THIN_THRESHOLD:
            issues.append("thin-contributors")
        audited.append({"framework": record["framework"], "contributors": record["contributors"], "source_url": record["source_url"], "issues": issues})
    counts = Counter()
    for item in audited:
        counts["total"] += 1
        for issue in item["issues"]:
            counts[issue] += 1
    summary = {"total": counts.get("total", 0), "missing": counts.get("missing-contributors", 0), "thin": counts.get("thin-contributors", 0), "ok": counts.get("total", 0) - counts.get("missing-contributors", 0) - counts.get("thin-contributors", 0)}
    return {"summary": summary, "records": audited}

def render_markdown(report):
    lines = ["# Framework Contributor Audit", "", f"Total: {report['summary']['total']} | OK: {report['summary']['ok']} | Thin (<10): {report['summary']['thin']} | Missing (0): {report['summary']['missing']}", "", "| Framework | Contributors | Status | Source |", "| --- | ---: | --- | --- |"]
    for item in report["records"]:
        status = "OK" if not item["issues"] else ", ".join(item["issues"])
        lines.append(f"| {item['framework']} | {item['contributors']} | {status} | {item['source_url']} |")
    return "\n".join(lines) + "\n"

def render_json(report):
    return json.dumps(report, indent=2) + "\n"

def render(report, fmt):
    if fmt == "json":
        return render_json(report)
    if fmt == "markdown":
        return render_markdown(report)
    raise ValueError("format must be markdown or json")

def build_parser():
    parser = argparse.ArgumentParser(description="Audit contributor counts for frameworks.")
    parser.add_argument("--input", required=True, help="Input CSV path")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None, help="Output path; defaults to stdout")
    parser.add_argument("--strict", action="store_true", help="Exit 2 when any row is flagged")
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = Path(args.input).read_text(encoding="utf-8")
        report = audit_records(parse_csv(text))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    output = render(report, args.format)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    if args.strict and (report["summary"]["missing"] or report["summary"]["thin"]):
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
