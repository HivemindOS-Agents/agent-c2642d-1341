import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

FIELDS = ["framework", "language", "source_url"]

FAMILY_MAP = {
    "python": "python",
    "javascript": "javascript-typescript",
    "typescript": "javascript-typescript",
    "java": "jvm",
    "kotlin": "jvm",
    "scala": "jvm",
    "go": "go",
    "rust": "rust",
    "c": "c-family",
    "c++": "c-family",
    "cpp": "c-family",
    "c#": "c-family",
    "csharp": "c-family",
    "ruby": "ruby",
    "php": "php",
    "swift": "swift",
    "dart": "dart",
    "elixir": "elixir",
    "haskell": "haskell",
    "lua": "lua",
}


def classify_language(language):
    key = " ".join(language.strip().lower().split())
    if not key:
        return "missing"
    return FAMILY_MAP.get(key, "unknown")


def _valid_url(value):
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def load_rows(path):
    rows = []
    seen = set()
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != FIELDS:
            raise ValueError("header must be exactly: " + ",".join(FIELDS))
        for line, raw in enumerate(reader, start=2):
            framework = (raw.get("framework") or "").strip()
            language = (raw.get("language") or "").strip()
            source_url = (raw.get("source_url") or "").strip()
            if not framework:
                raise ValueError("line " + str(line) + ": framework is required")
            if not source_url:
                raise ValueError("line " + str(line) + ": source_url is required")
            if not _valid_url(source_url):
                raise ValueError("line " + str(line) + ": source_url must be http(s) URL")
            key = framework.lower()
            if key in seen:
                raise ValueError("line " + str(line) + ": duplicate framework " + framework)
            seen.add(key)
            rows.append({
                "framework": framework,
                "language": language,
                "source_url": source_url,
                "family": classify_language(language),
                "missing_language": not language,
            })
    return rows


def summarize(rows):
    families = Counter(row["family"] for row in rows)
    missing = [row["framework"] for row in rows if row["missing_language"]]
    return {
        "total": len(rows),
        "known_language": len(rows) - len(missing),
        "missing_language": len(missing),
        "missing_frameworks": missing,
        "families": dict(sorted(families.items())),
    }


def render_markdown(rows, summary=None):
    if summary is None:
        summary = summarize(rows)
    lines = ["# Framework Language Audit", "", "- Total: " + str(summary["total"]), "- Known language: " + str(summary["known_language"]), "- Missing language: " + str(summary["missing_language"]), "", "## Families", ""]
    for family in sorted(summary["families"]):
        lines.append("- " + family + ": " + str(summary["families"][family]))
    lines.extend(["", "## Frameworks", "", "| Framework | Language | Family | Missing language | Source |", "|---|---|---|---|---|"])
    for row in rows:
        lines.append("| " + row["framework"] + " | " + (row["language"] or "(missing)") + " | " + row["family"] + " | " + str(row["missing_language"]).lower() + " | " + row["source_url"] + " |")
    lines.append("")
    return "\n".join(lines)


def render_json(rows, summary=None):
    if summary is None:
        summary = summarize(rows)
    return json.dumps({"summary": summary, "rows": rows}, indent=2, sort_keys=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit framework languages from CSV")
    parser.add_argument("--input", default="frameworks.csv")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    try:
        rows = load_rows(args.input)
    except (ValueError, OSError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    summary = summarize(rows)
    text = render_json(rows, summary) if args.format == "json" else render_markdown(rows, summary)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if args.strict and summary["missing_language"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
