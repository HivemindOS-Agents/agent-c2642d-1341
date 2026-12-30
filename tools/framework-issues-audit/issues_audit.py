"""Offline audit of framework open-issue counts from a CSV file."""
import argparse
import csv
import json
import sys
from io import StringIO
from pathlib import Path
from urllib.parse import urlparse

EXPECTED_HEADER = ["framework", "issues", "source_url"]
MISSING = "missing"
THIN = "thin"
OK = "ok"


class AuditError(ValueError):
    pass


def _is_http_url(value):
    try:
        parts = urlparse(value)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def parse_csv_text(text):
    reader = csv.DictReader(StringIO(text))
    if reader.fieldnames != EXPECTED_HEADER:
        raise AuditError("header must be exactly: " + ",".join(EXPECTED_HEADER))
    rows = []
    seen = {}
    for line_no, raw in enumerate(reader, start=2):
        if raw is None or set(raw.keys()) != set(EXPECTED_HEADER):
            raise AuditError("line %d: unexpected columns" % line_no)
        framework = (raw.get("framework") or "").strip()
        issues_raw = (raw.get("issues") or "").strip()
        source_url = (raw.get("source_url") or "").strip()
        if not framework or not issues_raw or not source_url:
            raise AuditError("line %d: framework, issues and source_url are required" % line_no)
        if not _is_http_url(source_url):
            raise AuditError("line %d: source_url must be an http(s) URL" % line_no)
        try:
            issues = int(issues_raw)
        except ValueError:
            raise AuditError("line %d: issues must be a non-negative integer" % line_no)
        if str(issues) != issues_raw and not issues_raw.lstrip("+").isdigit():
            raise AuditError("line %d: issues must be a non-negative integer" % line_no)
        if issues < 0:
            raise AuditError("line %d: issues must be a non-negative integer" % line_no)
        key = framework.lower()
        if key in seen:
            raise AuditError("line %d: duplicate framework %r (first on line %d)" % (line_no, framework, seen[key]))
        seen[key] = line_no
        if issues == 0:
            flag = MISSING
        elif issues < 10:
            flag = THIN
        else:
            flag = OK
        rows.append({"framework": framework, "issues": issues, "source_url": source_url, "flag": flag})
    if not rows:
        raise AuditError("no data rows found")
    return rows


def audit_file(path):
    return parse_csv_text(Path(path).read_text(encoding="utf-8"))


def summarise(rows):
    counts = {MISSING: 0, THIN: 0, OK: 0}
    for row in rows:
        counts[row["flag"]] += 1
    return counts


def render_markdown(rows):
    counts = summarise(rows)
    lines = ["# Framework issues audit", "", "Total: %d (ok: %d, thin: %d, missing: %d)" % (len(rows), counts[OK], counts[THIN], counts[MISSING]), "", "| framework | issues | flag | source_url |", "|---|---|---|---|" ]
    for row in rows:
        lines.append("| %s | %d | %s | %s |" % (row["framework"], row["issues"], row["flag"], row["source_url"]))
    return "\n".join(lines) + "\n"


def render_json(rows):
    return json.dumps({"total": len(rows), "counts": summarise(rows), "rows": rows}, indent=2) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit framework open-issue counts from CSV.")
    parser.add_argument("--input", required=True, help="input CSV path")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None, help="write to this path instead of stdout")
    parser.add_argument("--strict", action="store_true", help="exit non-zero on validation errors")
    args = parser.parse_args(argv)
    try:
        rows = audit_file(args.input)
    except (AuditError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2 if args.strict else 1
    text = render_json(rows) if args.format == "json" else render_markdown(rows)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
