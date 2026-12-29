import contextlib
import io
import json
from pathlib import Path

import testing_audit


def expect_error(text, word):
    try:
        testing_audit.parse_csv_text(text)
    except ValueError as exc:
        assert word in str(exc), str(exc)
        return
    raise AssertionError("expected ValueError containing " + word)


def main():
    entries = testing_audit.load_file(Path("frameworks.csv"))
    assert len(entries) >= 6, len(entries)
    by_name = {e.framework: e for e in entries}
    assert by_name["Django"].has_tests is True
    assert by_name["Django"].flags == []
    assert by_name["OldLib"].flags == ["missing-tests"]
    assert by_name["Legacy"].flags == ["missing-tests", "inconsistent"]
    summary = testing_audit.summarize(entries)
    assert summary["total"] == len(entries)
    assert summary["missing_tests"] == 2
    assert summary["inconsistent"] == 1
    assert summary["with_tests"] == len(entries) - 2
    md = testing_audit.render_markdown(entries)
    assert "Legacy" in md and "inconsistent" in md and "missing-tests" in md
    data = json.loads(testing_audit.render_json(entries))
    assert data["summary"]["total"] == len(entries)
    assert data["entries"][0]["framework"] == "Django"
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = testing_audit.main(["--input", "frameworks.csv", "--format", "json"])
    assert code == 0
    assert json.loads(buffer.getvalue())["summary"]["total"] == len(entries)
    buffer2 = io.StringIO()
    with contextlib.redirect_stdout(buffer2):
        code2 = testing_audit.main(["--input", "frameworks.csv", "--format", "markdown", "--strict"])
    assert code2 == 1
    assert "Framework Testing Audit" in buffer2.getvalue()
    expect_error("framework,has_tests,test_framework\nX,true,pytest\n", "header")
    expect_error("framework,has_tests,test_framework,source_url\nX,maybe,pytest,https://example.com/\n", "boolean")
    expect_error("framework,has_tests,test_framework,source_url\nX,true,pytest,ftp://example.com/\n", "http")
    expect_error("framework,has_tests,test_framework,source_url\nX,true,pytest,https://example.com/\nx,true,pytest,https://example.com/2\n", "duplicate")
    expect_error("framework,has_tests,test_framework,source_url\n,true,pytest,https://example.com/\n", "framework is required")
    print("self_test passed")


if __name__ == "__main__":
    main()
