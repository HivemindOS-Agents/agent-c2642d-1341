import argparse
import csv
import io
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

EXPECTED_HEADER = ["framework", "forks", "source_url"]
THIN_THRESHOLD = 10


def _is_http_url(value):
    try:
        parsed = urlparse(value)
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def parse_csv(text):
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        raise ValueError("empty CSV: missing header")
    if rows[0] != EXPECTED_HEADER:
        raise ValueError("invalid header: expected " + ",".join(EXPECTED_HEADER))
    records = []
    errors = []
    seen = {}
    for index, raw in enumerate(rows[1:], start=2):
        if not raw or all(not cell.strip() for cell in raw):
            continue
        if len(raw) != 3:
            errors.append("line " + str(index) + ": expected 3 fields, got " + str(len(raw)))
            continue
        framework = raw[0].strip()
        forks_raw = raw[1].strip()
        source_url = raw[2].strip()
        ok = True
        if not framework:
            errors.append("line " + str(index) + ": framework is required")
            ok = False
        if not forks_raw:
            errors.append("line " + str(index) + ": forks is required")
            ok = False
        if not source_url:
            errors.append("line " + str(index) + ": source_url is required")
            ok = False
        forks = None
        if forks_raw:
            try:
                if forks_raw.startswith("-") or forks_raw.startswith("+"):
                    raise ValueError("sign not allowed")
                forks = int(forks_raw)
                if str(forks) != forks_raw and not forks_raw.isdigit():
                    raise ValueError("not a plain integer")
                if forks < 0:
                    raise ValueError("negative")
            except ValueError:
                errors.append("line " + str(index) + ": forks must be a non-negative integer: " + forks_raw)
                ok = False
        if source_url and not _is_http_url(source_url):
            errors.append("line " + str(index) + ": source_url must be http(s): " + source_url)
            ok = False
        if framework:
            key = framework.lower()
            if key in seen:
                errors.append("line " + str(index) + ": duplicate framework (case-insensitive): " + framework)
                ok = False
            else:
                seen[key] = index
        if ok:
            records.append({"framework": framework, "forks": forks, "source_url": source_url})
    if errors:
        raise ValueError("; ".join(errors))
    return records


def status_for(forks):
    if forks == 0:
        return "missing"
    if forks < THIN_THRESHOLD:
        return "thin"
    return "ok"


def audit(records):
    rows = []
    counts = {"ok": 0, "thin": 0, "missing": 0, "total": 0}
    for record in records:
        status = status_for(record["forks"])
        counts[status] += 1
        counts["total"] += 1
        rows.append({"framework": record["framework"], "forks": record["forks"], "source_url": record["source_url"], "status": status})
    flagged = [row for row in rows if row["status"] != "ok"]
    return {"rows": rows, "flagged": flagged, "counts": counts, "thin_threshold": THIN_THRESHOLD}


def render_markdown(report):
    lines = []
    lines.append("# Framework Forks Audit")
    lines.append("")
    lines.append("Total: " + str(report["counts"]["total"]) + " | ok: " + str(report["counts"]["ok"]) + " | thin (<" + str(report["thin_threshold"]) + "): " + str(report["counts"]["thin"]) + " | missing (0): " + str(report["counts"]["missing"]))
    lines.append("")
    lines.append("| framework | forks | status | source_url |")
    lines.append("|---|---|---|---|")
    for row in report["rows"]:
        lines.append("| " + row["framework"] + " | " + str(row["forks"]) + " | " + row["status"] + " | " + row["source_url"] + " |")
    lines.append("")
    lines.append("## Flagged")
    lines.append("")
    if not report["flagged"]:
        lines.append("None")
    else:
        for row in report["flagged"]:
            lines.append("- " + row["framework"] + ": " + str(row["forks"]) + " forks (" + row["status"] + ")")
    lines.append("")
    return "\n".join(lines)


def render_json(report):
    return json.dumps(report, indent=2, sort_keys=True) + "\n"


def render(report, fmt):
    if fmt == "json":
        return render_json(report)
    return render_markdown(report)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit framework fork counts from CSV")
    parser.add_argument("--input", required=True, help="input CSV path")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None, help="output path, default stdout")
    parser.add_argument("--strict", action="store_true", help="exit 2 if any flagged row")
    args = parser.parse_args(argv)
    try:
        text = Path(args.input).read_text(encoding="utf-8")
        records = parse_csv(text)
    except (OSError, ValueError) as exc:
        sys.stderr.write("error: " + str(exc) + "\n")
        return 2
    report = audit(records)
    output = render(report, args.format)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    if args.strict and report["flagged"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
