import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

import contributor_count

def expect_error(text, label):
    try:
        contributor_count.parse_csv(text)
    except ValueError:
        return
    raise AssertionError(f"expected ValueError for {label}")

def main():
    fixture = Path(__file__).parent / "frameworks.csv"
    records = contributor_count.parse_csv(fixture.read_text(encoding="utf-8"))
    assert [r["framework"] for r in records] == ["ExampleAlpha", "ExampleBeta", "ExampleGamma", "ExampleDelta", "ExampleEpsilon"]
    assert [r["contributors"] for r in records] == [42, 5, 0, 9, 120]
    report = contributor_count.audit_records(records)
    assert report["summary"] == {"total": 5, "missing": 1, "thin": 2, "ok": 2}, report["summary"]
    by_name = {r["framework"]: r for r in report["records"]}
    assert by_name["ExampleAlpha"]["issues"] == []
    assert by_name["ExampleBeta"]["issues"] == ["thin-contributors"]
    assert by_name["ExampleGamma"]["issues"] == ["missing-contributors"]
    assert by_name["ExampleDelta"]["issues"] == ["thin-contributors"]
    assert by_name["ExampleEpsilon"]["issues"] == []
    md = contributor_count.render_markdown(report)
    assert md.startswith("# Framework Contributor Audit")
    assert "missing-contributors" in md and "thin-contributors" in md
    parsed = json.loads(contributor_count.render_json(report))
    assert parsed["summary"]["total"] == 5
    assert contributor_count.render(report, "markdown") == md
    valid = "framework,contributors,source_url\nSolo,10,https://example.com/solo\n"
    assert contributor_count.parse_csv(valid)[0]["contributors"] == 10
    expect_error("framework,contributors\nSolo,1\n", "bad header")
    expect_error("framework,contributors,source_url\nSolo,-1,https://example.com/s\n", "negative")
    expect_error("framework,contributors,source_url\nSolo,1.5,https://example.com/s\n", "float")
    expect_error("framework,contributors,source_url\nSolo,3,ftp://example.com/s\n", "bad url")
    expect_error("framework,contributors,source_url\nSolo,3,https://example.com/s\nSOLO,4,https://example.com/t\n", "duplicate")
    expect_error("framework,contributors,source_url\n,3,https://example.com/s\n", "missing framework")
    expect_error("framework,contributors,source_url\nSolo,,https://example.com/s\n", "missing contributors")
    out = StringIO()
    with redirect_stdout(out):
        code = contributor_count.main(["--input", str(fixture), "--format", "json"])
    assert code == 0
    assert json.loads(out.getvalue())["summary"]["thin"] == 2
    out2 = StringIO()
    with redirect_stdout(out2):
        code2 = contributor_count.main(["--input", str(fixture), "--format", "markdown", "--strict"])
    assert code2 == 2
    err = StringIO()
    with redirect_stderr(err):
        code3 = contributor_count.main(["--input", str(Path(__file__).parent / "does-not-exist.csv")])
    assert code3 == 2 and "error" in err.getvalue()
    print("self_test: all checks passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
