"""Self-test for version_audit: runs on fixtures and in-memory data only."""
import contextlib
import io
import json
import sys
from pathlib import Path

import version_audit


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_value_error(text, label):
    try:
        version_audit.parse_text(text)
    except ValueError:
        return
    raise AssertionError(f"expected ValueError for {label}")


def run_cli(args):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = version_audit.main(args)
    return code, buffer.getvalue()


def main():
    base = Path(__file__).parent
    fixture = (base / "frameworks.csv").read_text(encoding="utf-8")
    rows, findings = version_audit.audit_text(fixture)
    check(len(rows) >= 6, "fixture should have at least 6 rows")
    check(len({r.framework.lower() for r in rows}) == len(rows), "fixture rows should be distinct")
    issues = {item["framework"]: item["issue"] for item in findings}
    check(issues.get("GhostFramework") == "missing-version", "GhostFramework should be missing-version")
    check(issues.get("InconsistentFramework") == "inconsistent", "InconsistentFramework should be inconsistent")
    check("UndocFramework" not in issues, "undocumented row should not be flagged")
    check("Django" not in issues, "documented row should not be flagged")
    check(rows[0].framework == "Django" and rows[0].has_version is True and rows[0].version == "5.0", "first row parsed incorrectly")
    undoc = [r for r in rows if r.framework == "UndocFramework"][0]
    check(undoc.has_version is False and undoc.version == "", "undoc row parsed incorrectly")
    # Boolean spellings via in-memory text.
    text = "framework,has_version,version,source_url\nA,YES,1.0,https://example.com/a\nB,0,,https://example.com/b\n"
    mem_rows, mem_findings = version_audit.audit_text(text)
    check(mem_rows[0].has_version is True and mem_rows[1].has_version is False, "boolean spellings not parsed")
    check(mem_findings == [], "in-memory clean data should have no findings")
    # Rendering.
    markdown = version_audit.render_markdown(rows, findings)
    check("# Framework Version Audit" in markdown and "missing-version" in markdown and "inconsistent" in markdown, "markdown output incomplete")
    parsed = json.loads(version_audit.render_json(rows, findings))
    check(parsed["summary"]["rows"] == len(rows), "json summary row count wrong")
    check(parsed["summary"]["findings"] == len(findings), "json summary finding count wrong")
    check(parsed["findings"][0]["framework"] in issues, "json findings mismatch")
    # CLI via stdout only.
    code, out = run_cli(["--input", str(base / "frameworks.csv"), "--format", "json"])
    check(code == 0, "CLI json should exit 0")
    check(json.loads(out)["summary"]["rows"] >= 6, "CLI json output wrong")
    code, out = run_cli(["--input", str(base / "frameworks.csv"), "--format", "markdown"])
    check(code == 0 and "Framework Version Audit" in out, "CLI markdown should exit 0 with heading")
    code, out = run_cli(["--input", str(base / "frameworks.csv"), "--format", "json", "--strict"])
    check(code == 2, "CLI strict should exit 2 when findings present")
    code, out = run_cli(["--input", str(base / "frameworks.csv"), "--format", "json"])
    check(code == 0, "non-strict CLI should exit 0 despite findings")
    # Validation errors (in-memory only).
    expect_value_error("framework,version,source_url\nA,1.0,https://example.com\n", "bad header")
    expect_value_error("framework,has_version,version,source_url\n,true,1.0,https://example.com\n", "missing framework")
    expect_value_error("framework,has_version,version,source_url\nA,true,1.0,ftp://example.com\n", "bad url scheme")
    expect_value_error("framework,has_version,version,source_url\nA,maybe,1.0,https://example.com\n", "bad boolean")
    expect_value_error("framework,has_version,version,source_url\nA,true,1.0,https://example.com\nA,false,,https://example.com/2\n", "exact duplicate")
    expect_value_error("framework,has_version,version,source_url\nA,true,1.0,https://example.com\na,false,,https://example.com/2\n", "case-insensitive duplicate")
    expect_value_error("framework,has_version,version,source_url\nA,true,1.0,\n", "missing source_url")
    expect_value_error("framework,has_version,version,source_url\n", "no rows")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
