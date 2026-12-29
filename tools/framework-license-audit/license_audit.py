"""Audit framework licenses from a CSV and render a Markdown summary."""
import argparse
import csv
import json
import sys
from pathlib import Path

FIELDS = ["framework", "license", "source_url"]

PERMISSIVE = {
    "mit", "mit license", "apache-2.0", "apache 2.0", "apache license 2.0",
    "apache license, version 2.0", "bsd-2-clause", "bsd 2-clause", "bsd-3-clause",
    "bsd 3-clause", "bsd", "isc", "zlib", "unlicense", "cc0-1.0", "cc0",
    "postgresql", "mpl-2.0", "mozilla public license 2.0", "eupl-1.2",
    "artistic-2.0", "bsl-1.0", "boost software license 1.0",
}
COPYLEFT = {
    "gpl-2.0", "gpl-2.0-only", "gpl-2.0-or-later", "gpl-3.0", "gpl-3.0-only",
    "gpl-3.0-or-later", "gpl", "gnu general public license", "gnu general public license v3.0",
    "agpl-3.0", "agpl-3.0-only", "agpl-3.0-or-later", "agpl", "gnu affero general public license",
    "lgpl-2.1", "lgpl-2.1-only", "lgpl-2.1-or-later", "lgpl-3.0", "lgpl-3.0-only",
    "lgpl-3.0-or-later", "lgpl", "gnu lesser general public license",
    "epl-1.0", "epl-2.0", "eclipse public license 2.0", "cddl-1.0", "cddl",
    "cddl-1.1", "common development and distribution license",
}


def classify_license(license_name):
    text = (license_name or "").strip().lower()
    if not text:
        return "unknown"
    if text in PERMISSIVE:
        return "permissive"
    if text in COPYLEFT:
        return "copyleft"
    return "unknown"


def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("header must be: " + ",".join(FIELDS))
        rows = []
        for row in reader:
            if not any((row.get(f) or "").strip() for f in FIELDS):
                continue
            rows.append({f: (row.get(f) or "").strip() for f in FIELDS})
        return rows


def validate(rows):
    errors = []
    seen = set()
    for row in rows:
        name = row["framework"]
        if not name:
            errors.append("empty framework name")
            continue
        if name in seen:
            errors.append("duplicate framework: " + name)
        seen.add(name)
    return errors


def audit_rows(rows):
    errors = validate(rows)
    if errors:
        raise ValueError("; ".join(errors))
    audited = []
    for row in sorted(rows, key=lambda r: r["framework"].casefold()):
        missing = not row["license"]
        audited.append({
            "framework": row["framework"],
            "license": row["license"],
            "source_url": row["source_url"],
            "classification": classify_license(row["license"]),
            "missing_license": missing,
        })
    return audited


def summarize(audited):
    counts = {"permissive": 0, "copyleft": 0, "unknown": 0, "missing_license": 0, "total": len(audited)}
    for row in audited:
        counts[row["classification"]] += 1
        if row["missing_license"]:
            counts["missing_license"] += 1
    return counts


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_markdown(audited):
    lines = ["| framework | license | classification | missing_license | source_url |", "| --- | --- | --- | --- | --- |"]
    for row in audited:
        lines.append("| " + " | ".join(_cell(row[f]) for f in ["framework", "license", "classification", "missing_license", "source_url"]) + " |")
    counts = summarize(audited)
    lines.append("")
    lines.append("Summary: total=" + str(counts["total"]) + ", permissive=" + str(counts["permissive"]) + ", copyleft=" + str(counts["copyleft"]) + ", unknown=" + str(counts["unknown"]) + ", missing_license=" + str(counts["missing_license"]))
    flagged = [r["framework"] for r in audited if r["missing_license"]]
    lines.append("Missing licenses: " + ("; ".join(flagged) if flagged else "none"))
    return "\n".join(lines) + "\n"


def render_json(audited):
    return json.dumps({"rows": audited, "summary": summarize(audited)}, indent=2) + "\n"


def render(audited, fmt="markdown"):
    if fmt == "markdown":
        return render_markdown(audited)
    if fmt == "json":
        return render_json(audited)
    raise ValueError("unknown format: " + fmt)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit framework licenses")
    parser.add_argument("input", help="input CSV with header: " + ",".join(FIELDS))
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", help="output file, default stdout")
    parser.add_argument("--strict", action="store_true", help="exit 1 if any license is missing or unknown")
    args = parser.parse_args(argv)
    try:
        audited = audit_rows(load_rows(args.input))
        text = render(audited, args.format)
    except (OSError, ValueError, csv.Error) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    counts = summarize(audited)
    if args.strict and (counts["missing_license"] or counts["unknown"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
