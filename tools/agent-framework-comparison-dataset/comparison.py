"""Generate a sourced framework comparison table from CSV rows."""
import argparse
import csv
import json
import sys
from io import StringIO
from pathlib import Path

FIELDS = ["framework", "maintenance_status", "successor", "primary_use", "source_note"]
EXPECTED = {"AutoGen", "Microsoft Agent Framework", "Semantic Kernel", "LangGraph"}


def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("header must be: " + ",".join(FIELDS))
        return [dict(row) for row in reader if any(row.values())]


def validate(rows):
    names = [r["framework"].strip() for r in rows]
    errors = []
    if set(names) != EXPECTED:
        errors.append("expected frameworks " + ",".join(sorted(EXPECTED)) + " got " + ",".join(sorted(names)))
    if len(names) != len(set(names)):
        errors.append("duplicate framework rows")
    for row in rows:
        if not row["source_note"].strip():
            errors.append(row["framework"] + ": missing source_note")
        if not row["maintenance_status"].strip():
            errors.append(row["framework"] + ": missing maintenance_status")
    by_name = {r["framework"]: r for r in rows}
    if "AutoGen" in by_name:
        if "archived" not in by_name["AutoGen"]["maintenance_status"].lower():
            errors.append("AutoGen must be labelled archived")
        if by_name["AutoGen"]["successor"].strip() != "Microsoft Agent Framework":
            errors.append("AutoGen successor must be Microsoft Agent Framework")
    if "Semantic Kernel" in by_name and "maintenance" not in by_name["Semantic Kernel"]["maintenance_status"].lower():
        errors.append("Semantic Kernel must be labelled maintenance")
    return errors


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def to_markdown(rows):
    lines = ["| " + " | ".join(FIELDS) + " |", "| " + " | ".join("---" for _ in FIELDS) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(_cell(row[f]) for f in FIELDS) + " |")
    return "\n".join(lines) + "\n"


def to_csv(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def render(rows, fmt="markdown"):
    errors = validate(rows)
    if errors:
        raise ValueError("; ".join(errors))
    if fmt == "markdown":
        return to_markdown(rows)
    if fmt == "csv":
        return to_csv(rows)
    if fmt == "json":
        return json.dumps(rows, indent=2) + "\n"
    raise ValueError("unknown format: " + fmt)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render sourced framework comparison")
    parser.add_argument("input", help="input CSV with header: " + ",".join(FIELDS))
    parser.add_argument("--format", choices=["markdown", "csv", "json"], default="markdown")
    parser.add_argument("--output", help="output file, default stdout")
    args = parser.parse_args(argv)
    try:
        text = render(load_rows(args.input), args.format)
    except (OSError, ValueError, csv.Error) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
