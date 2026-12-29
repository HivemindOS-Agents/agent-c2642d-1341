import argparse
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

HEADER = ["framework", "has_tests", "test_framework", "source_url"]
TRUE_VALUES = {"true", "1", "yes", "y"}
FALSE_VALUES = {"false", "0", "no", "n"}


@dataclass
class Entry:
    framework: str
    has_tests: bool
    test_framework: str
    source_url: str
    flags: list


def parse_bool(value, field, line):
    text = value.strip().lower()
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    raise ValueError("line " + str(line) + ": " + field + " must be boolean, got " + repr(value))


def validate_url(value, field, line):
    text = value.strip()
    parts = urlparse(text)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("line " + str(line) + ": " + field + " must be http(s) URL, got " + repr(value))
    return text


def audit_rows(rows):
    entries = []
    seen = {}
    for index, raw in enumerate(rows):
        line = index + 2
        framework = str(raw.get("framework", "")).strip()
        has_tests_raw = str(raw.get("has_tests", "")).strip()
        test_framework = str(raw.get("test_framework", "")).strip()
        source_url = str(raw.get("source_url", "")).strip()
        if not framework:
            raise ValueError("line " + str(line) + ": framework is required")
        if not has_tests_raw:
            raise ValueError("line " + str(line) + ": has_tests is required")
        if not source_url:
            raise ValueError("line " + str(line) + ": source_url is required")
        key = framework.lower()
        if key in seen:
            raise ValueError("line " + str(line) + ": duplicate framework " + repr(framework) + " (first on line " + str(seen[key]) + ")")
        seen[key] = line
        has_tests = parse_bool(has_tests_raw, "has_tests", line)
        source_url = validate_url(source_url, "source_url", line)
        flags = []
        if not has_tests:
            flags.append("missing-tests")
        if not has_tests and test_framework:
            flags.append("inconsistent")
        entries.append(Entry(framework, has_tests, test_framework, source_url, flags))
    return entries


def parse_csv_text(text):
    reader = csv.DictReader(text.splitlines())
    if reader.fieldnames != HEADER:
        raise ValueError("header must be exactly " + ",".join(HEADER) + ", got " + repr(reader.fieldnames))
    rows = []
    for line, row in enumerate(reader, start=2):
        if row is None:
            continue
        if None in row:
            raise ValueError("line " + str(line) + ": extra columns")
        values = [row.get(name) for name in HEADER]
        if all(v is None or str(v).strip() == "" for v in values):
            continue
        rows.append({name: (row.get(name) or "") for name in HEADER})
    return audit_rows(rows)


def load_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return parse_csv_text(text)


def summarize(entries):
    counts = Counter()
    for entry in entries:
        counts["total"] += 1
        if entry.has_tests:
            counts["with_tests"] += 1
        else:
            counts["missing_tests"] += 1
        for flag in entry.flags:
            counts[flag] += 1
    return dict(counts)


def entry_dict(entry):
    return {"framework": entry.framework, "has_tests": entry.has_tests, "test_framework": entry.test_framework, "source_url": entry.source_url, "flags": list(entry.flags)}


def render_json(entries):
    return json.dumps({"summary": summarize(entries), "entries": [entry_dict(e) for e in entries]}, indent=2)


def render_markdown(entries):
    lines = ["# Framework Testing Audit", "", "Total: " + str(len(entries)), ""]
    summary = summarize(entries)
    lines.append("With tests: " + str(summary.get("with_tests", 0)) + " | Missing tests: " + str(summary.get("missing_tests", 0)) + " | Inconsistent: " + str(summary.get("inconsistent", 0)))
    lines.append("")
    lines.append("| Framework | Has Tests | Test Framework | Source URL | Flags |")
    lines.append("| --- | --- | --- | --- | --- |")
    for entry in entries:
        flags = ", ".join(entry.flags) if entry.flags else "-"
        lines.append("| " + entry.framework.replace("|", "/") + " | " + str(entry.has_tests).lower() + " | " + entry.test_framework.replace("|", "/") + " | " + entry.source_url + " | " + flags + " |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit framework testing presence from CSV.")
    parser.add_argument("--input", default="frameworks.csv")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    entries = load_file(args.input)
    text = render_json(entries) if args.format == "json" else render_markdown(entries)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    if args.strict and any(entry.flags for entry in entries):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
