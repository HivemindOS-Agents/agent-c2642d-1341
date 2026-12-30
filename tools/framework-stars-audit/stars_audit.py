import argparse
import csv
import json
import sys
from collections import Counter
from io import StringIO
from pathlib import Path
from urllib.parse import urlparse

HEADER = ["framework", "stars", "source_url"]
THIN_THRESHOLD = 100


class ValidationError(ValueError):
    pass


def _validate_url(value, line):
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValidationError(f"line {line}: source_url must be http(s): {value!r}")


def parse_text(text):
    reader = csv.reader(StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        raise ValidationError("empty CSV: missing header")
    if header != HEADER:
        raise ValidationError(f"header must be exactly {','.join(HEADER)}, got {','.join(header)}")
    rows = []
    seen = {}
    for line, record in enumerate(reader, start=2):
        if not record or all(not cell.strip() for cell in record):
            continue
        if len(record) != 3:
            raise ValidationError(f"line {line}: expected 3 fields, got {len(record)}")
        framework = record[0].strip()
        stars_text = record[1].strip()
        source_url = record[2].strip()
        if not framework:
            raise ValidationError(f"line {line}: framework is required")
        if not stars_text:
            raise ValidationError(f"line {line}: stars is required")
        if not source_url:
            raise ValidationError(f"line {line}: source_url is required")
        _validate_url(source_url, line)
        if not stars_text.isdigit():
            raise ValidationError(f"line {line}: stars must be a non-negative integer: {stars_text!r}")
        key = framework.casefold()
        if key in seen:
            raise ValidationError(f"line {line}: duplicate framework {framework!r} (first on line {seen[key]})")
        seen[key] = line
        rows.append({"framework": framework, "stars": int(stars_text), "source_url": source_url, "line": line})
    if not rows:
        raise ValidationError("CSV has no data rows")
    return rows


def parse_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return parse_text(text)


def audit(rows):
    items = []
    for row in rows:
        stars = row["stars"]
        if stars == 0:
            status = "missing"
        elif stars < THIN_THRESHOLD:
            status = "thin"
        else:
            status = "ok"
        items.append({"framework": row["framework"], "stars": stars, "source_url": row["source_url"], "status": status})
    counts = Counter(item["status"] for item in items)
    summary = {"total": len(items), "ok": counts.get("ok", 0), "thin": counts.get("thin", 0), "missing": counts.get("missing", 0)}
    return {"summary": summary, "items": items}


def render_markdown(report):
    s = report["summary"]
    lines = ["# Framework Stars Audit", "", f"Total: {s['total']} | OK: {s['ok']} | Thin (<100): {s['thin']} | Missing (0): {s['missing']}", "", "| framework | stars | status | source_url |", "| --- | --- | --- | --- |"]
    for item in report["items"]:
        lines.append(f"| {item['framework']} | {item['stars']} | {item['status']} | {item['source_url']} |")
    return "\n".join(lines) + "\n"


def render_json(report):
    return json.dumps(report, indent=2, sort_keys=True) + "\n"


def build_parser():
    parser = argparse.ArgumentParser(description="Audit framework star counts from a CSV file.")
    parser.add_argument("--input", required=True, help="CSV file with header framework,stars,source_url")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None, help="Output file; default is stdout")
    parser.add_argument("--strict", action="store_true", help="Exit 2 if any row is thin or missing")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        rows = parse_file(args.input)
    except ValidationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report = audit(rows)
    output = render_json(report) if args.format == "json" else render_markdown(report)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    if args.strict and (report["summary"]["thin"] or report["summary"]["missing"]):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
