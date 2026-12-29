"""Diff two framework,status CSV snapshots and render a Markdown table."""
import argparse
import csv
import json
import sys
from pathlib import Path

FIELDS = ["framework", "status"]
COMBINED_FIELDS = ["snapshot", "framework", "status"]


def _rows_from_reader(reader, expected):
    if reader.fieldnames != expected:
        raise ValueError("header must be: " + ",".join(expected))
    rows = []
    for row in reader:
        if not any((row.get(f) or "").strip() for f in expected):
            continue
        rows.append({f: (row.get(f) or "").strip() for f in expected})
    return rows


def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return _rows_from_reader(csv.DictReader(handle), FIELDS)


def load_combined(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        raw = _rows_from_reader(csv.DictReader(handle), COMBINED_FIELDS)
    snapshots = {}
    for row in raw:
        snapshots.setdefault(row["snapshot"], []).append({"framework": row["framework"], "status": row["status"]})
    return snapshots


def validate(rows, label="snapshot"):
    errors = []
    seen = set()
    for row in rows:
        name = row["framework"]
        if not name:
            errors.append(label + ": empty framework name")
            continue
        if name in seen:
            errors.append(label + ": duplicate framework: " + name)
        seen.add(name)
        if not row["status"]:
            errors.append(name + ": missing status")
    return errors


def _by_name(rows, label):
    errors = validate(rows, label)
    if errors:
        raise ValueError("; ".join(errors))
    return {row["framework"]: row["status"] for row in rows}


def diff_rows(before_rows, after_rows):
    before = _by_name(before_rows, "before")
    after = _by_name(after_rows, "after")
    entries = []
    for name in sorted(set(before) | set(after)):
        old = before.get(name, "")
        new = after.get(name, "")
        if name not in before:
            change = "added"
        elif name not in after:
            change = "removed"
        elif old != new:
            change = "changed"
        else:
            change = "unchanged"
        entries.append({"framework": name, "before": old, "after": new, "change": change})
    return entries


def summarize(entries):
    counts = {"added": 0, "removed": 0, "changed": 0, "unchanged": 0}
    for entry in entries:
        counts[entry["change"]] += 1
    return counts


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_markdown(entries, include_unchanged=True):
    shown = [e for e in entries if include_unchanged or e["change"] != "unchanged"]
    lines = ["| framework | before | after | change |", "| --- | --- | --- | --- |"]
    for entry in shown:
        lines.append("| " + " | ".join(_cell(entry[f]) for f in ["framework", "before", "after", "change"]) + " |")
    counts = summarize(entries)
    lines.append("")
    lines.append("Summary: added=" + str(counts["added"]) + ", removed=" + str(counts["removed"]) + ", changed=" + str(counts["changed"]) + ", unchanged=" + str(counts["unchanged"]))
    return "\n".join(lines) + "\n"


def render_json(entries, include_unchanged=True):
    shown = [e for e in entries if include_unchanged or e["change"] != "unchanged"]
    return json.dumps({"entries": shown, "summary": summarize(entries)}, indent=2) + "\n"


def render(entries, fmt="markdown", include_unchanged=True):
    if fmt == "markdown":
        return render_markdown(entries, include_unchanged)
    if fmt == "json":
        return render_json(entries, include_unchanged)
    raise ValueError("unknown format: " + fmt)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Diff two framework status snapshots")
    parser.add_argument("before", nargs="?", help="before CSV with header: framework,status")
    parser.add_argument("after", nargs="?", help="after CSV with header: framework,status")
    parser.add_argument("--combined", help="combined CSV with header snapshot,framework,status; uses its first two snapshots in file order")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", help="output file, default stdout")
    parser.add_argument("--changes-only", action="store_true", help="omit unchanged rows from output")
    args = parser.parse_args(argv)
    try:
        if args.combined:
            snapshots = load_combined(args.combined)
            names = list(snapshots.keys())
            if len(names) != 2:
                raise ValueError("combined file must contain exactly two snapshots, got " + str(len(names)))
            entries = diff_rows(snapshots[names[0]], snapshots[names[1]])
        elif args.before and args.after:
            entries = diff_rows(load_rows(args.before), load_rows(args.after))
        else:
            raise ValueError("give before and after CSVs, or --combined FILE")
        text = render(entries, args.format, not args.changes_only)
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
