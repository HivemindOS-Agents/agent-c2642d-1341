"""Flag stale current frameworks from a CSV of last release dates."""
import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

FIELDS = ["framework", "status", "last_release_date", "source_url"]
STATUSES = ("current", "maintenance", "archived", "deprecated")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
STALE_DAYS = 365


def parse_date(text):
    value = (text or "").strip()
    if not DATE_RE.match(value):
        raise ValueError("invalid ISO date: " + repr(text))
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("invalid ISO date: " + repr(text))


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
        if row["status"].lower() not in STATUSES:
            errors.append(name + ": unknown status: " + row["status"])
        try:
            parse_date(row["last_release_date"])
        except ValueError as exc:
            errors.append(name + ": " + str(exc))
        if not row["source_url"]:
            errors.append(name + ": missing source_url")
    return errors


def audit_rows(rows, as_of):
    errors = validate(rows)
    if errors:
        raise ValueError("; ".join(errors))
    audited = []
    for row in rows:
        released = parse_date(row["last_release_date"])
        if released > as_of:
            raise ValueError(row["framework"] + ": last_release_date is after as-of date")
        age = (as_of - released).days
        status = row["status"].lower()
        audited.append({
            "framework": row["framework"],
            "status": status,
            "last_release_date": row["last_release_date"],
            "source_url": row["source_url"],
            "age_days": age,
            "stale": status == "current" and age > STALE_DAYS,
        })
    audited.sort(key=lambda r: (-r["age_days"], r["framework"].casefold()))
    return audited


def summarize(audited):
    counts = {"total": len(audited), "current": 0, "stale_current": 0, "maintenance": 0, "archived": 0, "deprecated": 0}
    for row in audited:
        counts[row["status"]] += 1
        if row["stale"]:
            counts["stale_current"] += 1
    return counts


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_markdown(audited):
    lines = ["| framework | status | last_release_date | age_days | stale | source_url |", "| --- | --- | --- | --- | --- | --- |"]
    for row in audited:
        lines.append("| " + " | ".join(_cell(row[f]) for f in ["framework", "status", "last_release_date", "age_days", "stale", "source_url"]) + " |")
    counts = summarize(audited)
    lines.append("")
    lines.append("Summary: total=" + str(counts["total"]) + ", current=" + str(counts["current"]) + ", stale_current=" + str(counts["stale_current"]) + ", maintenance=" + str(counts["maintenance"]) + ", archived=" + str(counts["archived"]) + ", deprecated=" + str(counts["deprecated"]))
    stale = [r["framework"] for r in audited if r["stale"]]
    lines.append("Stale current frameworks: " + ("; ".join(stale) if stale else "none"))
    return "\n".join(lines) + "\n"


def render_json(audited, as_of):
    return json.dumps({"as_of": as_of.isoformat(), "stale_threshold_days": STALE_DAYS, "rows": audited, "summary": summarize(audited)}, indent=2) + "\n"


def render(audited, as_of, fmt="markdown"):
    if fmt == "markdown":
        return render_markdown(audited)
    if fmt == "json":
        return render_json(audited, as_of)
    raise ValueError("unknown format: " + fmt)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Flag stale current frameworks")
    parser.add_argument("input", help="input CSV with header: " + ",".join(FIELDS))
    parser.add_argument("--as-of", default=date.today().isoformat(), help="reference date YYYY-MM-DD, default today")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", help="output file, default stdout")
    parser.add_argument("--strict", action="store_true", help="exit 1 if any current framework is stale")
    args = parser.parse_args(argv)
    try:
        as_of = parse_date(args.as_of)
        audited = audit_rows(load_rows(args.input), as_of)
        text = render(audited, as_of, args.format)
    except (OSError, ValueError, csv.Error) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if args.strict and summarize(audited)["stale_current"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
