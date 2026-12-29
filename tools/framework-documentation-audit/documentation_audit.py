import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

HEADER = ["framework", "has_docs", "docs_url", "source_url"]
TRUE_TOKENS = {"true", "yes", "1", "y"}
FALSE_TOKENS = {"false", "no", "0", "n"}


def _valid_url(value):
    if value != value.strip() or " " in value:
        return False
    parts = urlparse(value)
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def normalize_has_docs(value, framework):
    token = value.strip().lower()
    if token in TRUE_TOKENS:
        return True
    if token in FALSE_TOKENS:
        return False
    raise ValueError(f"{framework}: has_docs must be true/false/yes/no/1/0, got {value!r}")


def load_rows(path):
    text_path = Path(path)
    with text_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != HEADER:
            raise ValueError(f"header must be {','.join(HEADER)}, got {reader.fieldnames}")
        rows = []
        seen = set()
        for line, raw in enumerate(reader, start=2):
            if raw is None or set(raw.keys()) != set(HEADER):
                raise ValueError(f"line {line}: malformed row")
            framework = (raw["framework"] or "").strip()
            source_url = (raw["source_url"] or "").strip()
            docs_url = (raw["docs_url"] or "").strip()
            has_raw = (raw["has_docs"] or "").strip()
            if not framework:
                raise ValueError(f"line {line}: framework is required")
            key = framework.lower()
            if key in seen:
                raise ValueError(f"line {line}: duplicate framework {framework!r}")
            seen.add(key)
            if not has_raw:
                raise ValueError(f"line {line}: {framework}: has_docs is required")
            has_docs = normalize_has_docs(has_raw, framework)
            if not source_url:
                raise ValueError(f"line {line}: {framework}: source_url is required")
            if not _valid_url(source_url):
                raise ValueError(f"line {line}: {framework}: source_url must be http(s) URL")
            if docs_url and not _valid_url(docs_url):
                raise ValueError(f"line {line}: {framework}: docs_url must be http(s) URL")
            rows.append({"framework": framework, "has_docs": has_docs, "docs_url": docs_url, "source_url": source_url})
    return rows


def audit_rows(rows):
    audited = []
    for row in rows:
        issues = []
        missing_docs = False
        if not row["has_docs"]:
            missing_docs = True
            issues.append("has_docs is false")
        if not row["docs_url"]:
            missing_docs = True
            issues.append("docs_url is missing")
        if not row["has_docs"] and row["docs_url"]:
            issues.append("inconsistent: docs_url present but has_docs is false")
        if row["has_docs"] and row["docs_url"]:
            issues.append("")
            issues = []
        audited.append({"framework": row["framework"], "has_docs": row["has_docs"], "docs_url": row["docs_url"], "source_url": row["source_url"], "missing_docs": missing_docs, "issues": issues})
    total = len(audited)
    missing = sum(1 for item in audited if item["missing_docs"])
    return {"total": total, "with_docs": total - missing, "missing_docs": missing, "rows": audited}


def render_markdown(report):
    lines = []
    lines.append("# Framework Documentation Audit")
    lines.append("")
    lines.append(f"Total frameworks: {report['total']}")
    lines.append(f"With docs: {report['with_docs']}")
    lines.append(f"Missing docs: {report['missing_docs']}")
    lines.append("")
    lines.append("| framework | has_docs | docs_url | missing_docs | issues |")
    lines.append("|---|---|---|---|---|")
    for row in report["rows"]:
        issues = "; ".join(row["issues"]) if row["issues"] else "none"
        lines.append(f"| {row['framework']} | {str(row['has_docs']).lower()} | {row['docs_url'] or '-'} | {str(row['missing_docs']).lower()} | {issues} |")
    lines.append("")
    return "\n".join(lines)


def render_json(report):
    return json.dumps(report, indent=2, sort_keys=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit framework documentation presence in a CSV file.")
    default_input = Path(__file__).parent / "frameworks.csv"
    parser.add_argument("--input", default=str(default_input), help="CSV input path")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default="", help="Output file (default: stdout)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when any framework is missing docs")
    args = parser.parse_args(argv)
    try:
        rows = load_rows(args.input)
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    report = audit_rows(rows)
    text = render_json(report) if args.format == "json" else render_markdown(report)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    if args.strict and report["missing_docs"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
