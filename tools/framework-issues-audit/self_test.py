"""Self-test for issues_audit: run with no arguments, no network."""
import json
import sys
from pathlib import Path

import issues_audit


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_error(text, needle):
    try:
        issues_audit.parse_csv_text(text)
    except issues_audit.AuditError as exc:
        check(needle in str(exc), "expected %r in %r" % (needle, str(exc)))
        return
    raise AssertionError("expected AuditError containing %r" % needle)


def main():
    fixture = Path("frameworks.csv").read_text(encoding="utf-8")
    rows = issues_audit.parse_csv_text(fixture)
    check(len(rows) == 7, "fixture should have 7 rows, got %d" % len(rows))
    flags = {row["framework"]: row["flag"] for row in rows}
    check(flags["AlphaWeb"] == "ok", "AlphaWeb should be ok")
    check(flags["GammaUI"] == "ok", "10 issues should be ok boundary")
    check(flags["DeltaCore"] == "thin", "9 issues should be thin")
    check(flags["EpsilonLib"] == "thin", "1 issue should be thin")
    check(flags["ZetaBase"] == "missing", "0 issues should be missing")
    check(issues_audit.summarise(rows) == {"missing": 2, "thin": 2, "ok": 3}, "summary counts wrong")
    md = issues_audit.render_markdown(rows)
    check("# Framework issues audit" in md and "| AlphaWeb | 1520 | ok |" in md, "markdown render wrong")
    data = json.loads(issues_audit.render_json(rows))
    check(data["total"] == 7 and data["counts"]["missing"] == 2, "json render wrong")
    check(issues_audit.main(["--input", "frameworks.csv", "--format", "json"]) == 0, "CLI json should succeed")
    check(issues_audit.main(["--input", "frameworks.csv", "--format", "markdown", "--strict"]) == 0, "CLI strict on valid input should succeed")
    expect_error("framework,issues\nA,1\n", "header must be exactly")
    expect_error("framework,issues,source_url\n,1,https://example.com/x\n", "required")
    expect_error("framework,issues,source_url\nA,1,ftp://example.com/x\n", "http(s)")
    expect_error("framework,issues,source_url\nA,-1,https://example.com/x\n", "non-negative integer")
    expect_error("framework,issues,source_url\nA,nope,https://example.com/x\n", "non-negative integer")
    expect_error("framework,issues,source_url\nAlpha,5,https://example.com/a\nALPHA,6,https://example.com/b\n", "duplicate")
    expect_error("framework,issues,source_url\n", "no data rows")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
