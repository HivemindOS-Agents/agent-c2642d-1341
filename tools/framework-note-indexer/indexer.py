"""Scan Markdown research notes and build a framework index."""
import argparse
import csv
import re
import sys
from io import StringIO
from pathlib import Path

FIELDS = ["framework", "status", "source_urls", "source_file"]
URL_RE = re.compile(r"https?://[^\s)\]\"'<>]+")
HEADING_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
STATUS_RE = re.compile(r"^\s*(?:maintenance\s+)?status\s*[:\-]\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)


def extract_urls(text):
    seen = []
    for url in URL_RE.findall(text):
        cleaned = url.rstrip(".,;")
        if cleaned not in seen:
            seen.append(cleaned)
    return seen


def parse_note(text, source_file=""):
    heading = HEADING_RE.search(text)
    if heading:
        framework = heading.group(1).strip()
    elif source_file:
        framework = Path(source_file).stem.replace("-", " ").replace("_", " ").strip()
    else:
        framework = ""
    status_match = STATUS_RE.search(text)
    status = status_match.group(1).strip() if status_match else ""
    return {"framework": framework, "status": status, "source_urls": "; ".join(extract_urls(text)), "source_file": source_file}


def scan_directory(directory):
    path = Path(directory)
    if path.is_file():
        return [parse_note(path.read_text(encoding="utf-8"), path.name)]
    if path.is_dir():
        rows = []
        for candidate in sorted(path.glob("*.md")):
            if candidate.is_file():
                rows.append(parse_note(candidate.read_text(encoding="utf-8"), candidate.name))
        return rows
    raise FileNotFoundError(str(directory))


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_markdown(rows):
    lines = ["| " + " | ".join(FIELDS) + " |", "| " + " | ".join("---" for _ in FIELDS) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(_cell(row[f]) for f in FIELDS) + " |")
    return "\n".join(lines) + "\n"


def render_csv(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def render(rows, fmt="markdown"):
    if fmt == "markdown":
        return render_markdown(rows)
    if fmt == "csv":
        return render_csv(rows)
    raise ValueError("unknown format: " + fmt)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Index framework research notes")
    parser.add_argument("input", help="Markdown note file or directory of .md notes")
    parser.add_argument("--format", choices=["markdown", "csv"], default="markdown")
    parser.add_argument("--output", help="output file, default stdout")
    args = parser.parse_args(argv)
    try:
        text = render(scan_directory(args.input), args.format)
    except (OSError, ValueError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
