import json
import sys
import tempfile
from pathlib import Path

import documentation_audit as tool


def expect_error(rows_text):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "bad.csv"
        path.write_text(rows_text, encoding="utf-8")
        try:
            tool.load_rows(str(path))
        except ValueError:
            return True
    return False


def main():
    base = Path(__file__).parent
    rows = tool.load_rows(str(base / "frameworks.csv"))
    assert len(rows) == 6, rows
    report = tool.audit_rows(rows)
    assert report["total"] == 6
    assert report["missing_docs"] == 3, report
    assert report["with_docs"] == 3
    by_name = {row["framework"]: row for row in report["rows"]}
    assert by_name["LangChain"]["missing_docs"] is False
    assert by_name["Flask"]["missing_docs"] is True
    assert by_name["OldLib"]["missing_docs"] is True
    assert by_name["QuirkLib"]["missing_docs"] is True
    assert any("inconsistent" in item for item in by_name["QuirkLib"]["issues"])
    markdown = tool.render_markdown(report)
    assert "Framework Documentation Audit" in markdown
    assert "Flask" in markdown and "missing_docs" in markdown
    parsed = json.loads(tool.render_json(report))
    assert parsed["missing_docs"] == 3
    assert tool.main(["--input", str(base / "frameworks.csv"), "--format", "json"]) == 0
    assert tool.main(["--input", str(base / "frameworks.csv"), "--strict"]) == 1
    assert expect_error("framework,has_docs,docs_url,source_url\nDup,true,https://a.example,https://a.example\ndup,true,https://b.example,https://b.example\n")
    assert expect_error("framework,has_docs,docs_url,source_url\nBad,true,not-a-url,https://a.example\n")
    assert expect_error("framework,has_docs,docs_url,source_url\nBad,maybe,https://a.example,https://a.example\n")
    assert expect_error("framework,has_docs,docs_url,source_url\nBad,true,https://a.example,ftp://a.example\n")
    assert expect_error("wrong,header\nBad,true\n")
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
