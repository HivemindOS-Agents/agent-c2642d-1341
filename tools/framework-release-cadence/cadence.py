"""Release cadence: per-framework release gaps from a CSV."""
import argparse
import csv
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REQUIRED_FIELDS = ["framework", "release_date", "source_url"]
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_date(value, line_no):
    text = (value or "").strip()
    if not _DATE_RE.match(text):
        raise ValueError("line %d: release_date %r is not ISO YYYY-MM-DD" % (line_no, value))
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("line %d: release_date %r is not a valid date" % (line_no, value))


def load_rows(path):
    rows = []
    seen = set()
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("missing header, expected: %s" % ",".join(REQUIRED_FIELDS))
        header = [name.strip() for name in reader.fieldnames]
        if header != REQUIRED_FIELDS:
            raise ValueError("header must be exactly %s, got %s" % (",".join(REQUIRED_FIELDS), ",".join(header)))
        for line_no, raw in enumerate(reader, start=2):
            if raw is None or all(not (v or "").strip() for v in raw.values()):
                continue
            record = {}
            for field in REQUIRED_FIELDS:
                value = (raw.get(field) or "").strip()
                if not value:
                    raise ValueError("line %d: missing required field %r" % (line_no, field))
                record[field] = value
            day = parse_date(record["release_date"], line_no)
            key = (record["framework"].lower(), day.isoformat())
            if key in seen:
                raise ValueError("line %d: duplicate release for %r on %s" % (line_no, record["framework"], day.isoformat()))
            seen.add(key)
            record["_date"] = day
            rows.append(record)
    if not rows:
        raise ValueError("no data rows found")
    return rows


def gap_stats(gaps):
    if not gaps:
        return {"count": 0, "min": None, "max": None, "mean": None, "median": None}
    return {
        "count": len(gaps),
        "min": min(gaps),
        "max": max(gaps),
        "mean": round(statistics.fmean(gaps), 2),
        "median": float(statistics.median(gaps)),
    }


def build_report(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["framework"]].append(row)
    frameworks = []
    for name in sorted(grouped, key=lambda x: x.lower()):
        items = sorted(grouped[name], key=lambda r: r["_date"])
        dates = [r["_date"] for r in items]
        gaps = [(dates[i + 1] - dates[i]).days for i in range(len(dates) - 1)]
        frameworks.append({
            "framework": name,
            "release_count": len(dates),
            "first_release": dates[0].isoformat(),
            "last_release": dates[-1].isoformat(),
            "gaps_days": gaps,
            "stats": gap_stats(gaps),
        })
    total_gaps = []
    for entry in frameworks:
        total_gaps.extend(entry["gaps_days"])
    return {"frameworks": frameworks, "overall": gap_stats(total_gaps), "framework_count": len(frameworks), "release_count": len(rows)}


def render_markdown(report):
    lines = ["# Release Cadence", "", "Frameworks: %d | Releases: %d" % (report["framework_count"], report["release_count"]), ""]
    lines.append("| Framework | Releases | First | Last | Gap count | Min (d) | Max (d) | Mean (d) | Median (d) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for e in report["frameworks"]:
        s = e["stats"]
        def fmt(v):
            return "-" if v is None else str(v)
        lines.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s |" % (
            e["framework"], e["release_count"], e["first_release"], e["last_release"],
            fmt(s["count"]), fmt(s["min"]), fmt(s["max"]), fmt(s["mean"]), fmt(s["median"])))
    lines.append("")
    lines.append("Overall gaps: count=%s min=%s max=%s mean=%s median=%s" % (
        report["overall"]["count"], report["overall"]["min"], report["overall"]["max"],
        report["overall"]["mean"], report["overall"]["median"]))
    lines.append("")
    for e in report["frameworks"]:
        lines.append("## %s: gaps=%s" % (e["framework"], ", ".join(str(g) for g in e["gaps_days"]) or "none"))
    lines.append("")
    return "\n".join(lines)


def render_json(report):
    return json.dumps(report, indent=2, sort_keys=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compute per-framework release gaps.")
    parser.add_argument("--input", default="releases.csv", help="input CSV path")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None, help="write to file instead of stdout")
    parser.add_argument("--strict", action="store_true", help="exit 1 on validation error")
    args = parser.parse_args(argv)
    try:
        rows = load_rows(args.input)
    except (ValueError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1 if args.strict else 1
    report = build_report(rows)
    text = render_json(report) if args.format == "json" else render_markdown(report)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
