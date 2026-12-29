"""Check framework successor rows and render a successor graph."""
import argparse
import csv
import json
import sys
from io import StringIO
from pathlib import Path

FIELDS = ["framework", "status", "successor"]
TERMINAL = ("current", "active")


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


def find_cycles(rows):
    edges = {}
    for row in rows:
        if row["successor"]:
            edges[row["framework"]] = row["successor"]
    cycles = []
    seen_cycles = set()
    state = {}
    stack = []

    def visit(node):
        state[node] = 1
        stack.append(node)
        nxt = edges.get(node)
        if nxt is not None:
            if state.get(nxt, 0) == 1:
                start = stack.index(nxt)
                cycle = tuple(stack[start:] + [nxt])
                if cycle not in seen_cycles:
                    seen_cycles.add(cycle)
                    cycles.append(list(cycle))
            elif state.get(nxt, 0) == 0 and nxt in edges:
                visit(nxt)
        stack.pop()
        state[node] = 2

    for row in rows:
        if state.get(row["framework"], 0) == 0:
            visit(row["framework"])
    return cycles


def find_missing(rows):
    names = {r["framework"] for r in rows}
    missing = []
    for row in rows:
        succ = row["successor"]
        if succ and succ not in names:
            missing.append({"framework": row["framework"], "successor": succ})
    return missing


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
        if not row["status"]:
            errors.append(name + ": missing status")
    for item in find_missing(rows):
        errors.append(item["framework"] + ": missing successor row for " + item["successor"])
    for cycle in find_cycles(rows):
        errors.append("cycle: " + " -> ".join(cycle))
    return errors


def _id(name, index):
    return "F" + str(index)


def render_mermaid(rows):
    lines = ["```mermaid", "graph TD"]
    ids = {}
    for i, row in enumerate(rows):
        node = _id(row["framework"], i)
        ids[row["framework"]] = node
        label = row["framework"].replace('"', "'")
        lines.append("    " + node + '["' + label + " (" + row["status"] + ')"]')
    for i, row in enumerate(rows):
        succ = row["successor"]
        if not succ:
            continue
        src = ids[row["framework"]]
        if succ in ids:
            dst = ids[succ]
        else:
            dst = "F_missing_" + str(i)
            lines.append("    " + dst + '["' + succ.replace('"', "'") + ' (missing)"]')
        lines.append("    " + src + " --> " + dst)
    lines.append("```")
    return "\n".join(lines) + "\n"


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_markdown(rows):
    lines = ["| framework | status | successor |", "| --- | --- | --- |"]
    for row in rows:
        lines.append("| " + " | ".join(_cell(row[f]) for f in FIELDS) + " |")
    lines.append("")
    cycles = find_cycles(rows)
    missing = find_missing(rows)
    lines.append("Cycles: " + ("; ".join(" -> ".join(c) for c in cycles) if cycles else "none"))
    lines.append("Missing successors: " + ("; ".join(m["framework"] + " -> " + m["successor"] for m in missing) if missing else "none"))
    return "\n".join(lines) + "\n"


def render_report(rows):
    return {"rows": rows, "cycles": find_cycles(rows), "missing_successors": find_missing(rows), "errors": validate(rows)}


def render(rows, fmt="all"):
    if fmt == "mermaid":
        return render_mermaid(rows)
    if fmt == "markdown":
        return render_markdown(rows)
    if fmt == "json":
        return json.dumps(render_report(rows), indent=2) + "\n"
    if fmt == "all":
        return render_mermaid(rows) + "\n" + render_markdown(rows)
    raise ValueError("unknown format: " + fmt)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check framework successors and render a graph")
    parser.add_argument("input", help="input CSV with header: " + ",".join(FIELDS))
    parser.add_argument("--format", choices=["all", "mermaid", "markdown", "json"], default="all")
    parser.add_argument("--output", help="output file, default stdout")
    parser.add_argument("--strict", action="store_true", help="exit 1 if cycles or missing successors are found")
    args = parser.parse_args(argv)
    try:
        rows = load_rows(args.input)
        text = render(rows, args.format)
    except (OSError, ValueError, csv.Error) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if args.strict and validate(rows):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
