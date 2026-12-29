import json
import sys
import tempfile
from pathlib import Path

import language_audit


def expect_error(fn, label):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("expected ValueError: " + label)


def main():
    here = Path(__file__).parent
    rows = language_audit.load_rows(here / "frameworks.csv")
    assert len(rows) == 9, rows
    by_name = {row["framework"]: row for row in rows}
    assert by_name["Django"]["family"] == "python"
    assert by_name["React"]["family"] == "javascript-typescript"
    assert by_name["NestJS"]["family"] == "javascript-typescript"
    assert by_name["Spring"]["family"] == "jvm"
    assert by_name["Laravel"]["family"] == "php"
    assert by_name["Flutter"]["family"] == "dart"
    assert by_name["Gin"]["family"] == "go"
    assert by_name["Example Unlisted"]["missing_language"] is True
    assert by_name["Example Unlisted"]["family"] == "missing"
    summary = language_audit.summarize(rows)
    assert summary["total"] == 9
    assert summary["known_language"] == 8
    assert summary["missing_language"] == 1
    assert summary["missing_frameworks"] == ["Example Unlisted"]
    assert summary["families"] == {"dart": 1, "go": 1, "javascript-typescript": 2, "jvm": 1, "missing": 1, "php": 1, "python": 1, "ruby": 1}, summary
    md = language_audit.render_markdown(rows, summary)
    assert "# Framework Language Audit" in md
    assert "| Django | Python | python | false |" in md
    assert "(missing)" in md
    payload = json.loads(language_audit.render_json(rows, summary))
    assert payload["summary"]["total"] == 9
    assert payload["rows"][0]["framework"] == "Django"
    assert language_audit.classify_language("  Kotlin ") == "jvm"
    assert language_audit.classify_language("") == "missing"
    assert language_audit.classify_language("Brainfuck") == "unknown"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.json"
        assert language_audit.main(["--input", str(here / "frameworks.csv"), "--format", "json", "--output", str(out)]) == 0
        assert json.loads(out.read_text(encoding="utf-8"))["summary"]["missing_language"] == 1
        assert language_audit.main(["--input", str(here / "frameworks.csv"), "--format", "markdown", "--strict"]) == 1
        good = Path(tmp) / "good.csv"
        good.write_text("framework,language,source_url\nSolo,Python,https://example.com/solo\n", encoding="utf-8")
        assert language_audit.main(["--input", str(good), "--strict", "--output", str(Path(tmp) / "g.md")]) == 0
        bad_url = Path(tmp) / "bad.csv"
        bad_url.write_text("framework,language,source_url\nSolo,Python,not-a-url\n", encoding="utf-8")
        expect_error(lambda: language_audit.load_rows(bad_url), "bad url")
        dup = Path(tmp) / "dup.csv"
        dup.write_text("framework,language,source_url\nSolo,Python,https://example.com/a\nsolo,Go,https://example.com/b\n", encoding="utf-8")
        expect_error(lambda: language_audit.load_rows(dup), "duplicate")
        bad_header = Path(tmp) / "header.csv"
        bad_header.write_text("framework,lang,source_url\nSolo,Python,https://example.com/a\n", encoding="utf-8")
        expect_error(lambda: language_audit.load_rows(bad_header), "header")
        missing_fw = Path(tmp) / "missing.csv"
        missing_fw.write_text("framework,language,source_url\n,Python,https://example.com/a\n", encoding="utf-8")
        expect_error(lambda: language_audit.load_rows(missing_fw), "required framework")
        assert language_audit.main(["--input", str(bad_url)]) == 2
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
