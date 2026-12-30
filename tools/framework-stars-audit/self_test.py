import json
import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import stars_audit

HERE = Path(__file__).parent


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_validation_error(text, label):
    try:
        stars_audit.parse_text(text)
    except stars_audit.ValidationError:
        return
    raise AssertionError(f"expected ValidationError: {label}")


def run_tests():
    rows = stars_audit.parse_file(HERE / "frameworks.csv")
    check(len(rows) == 5, "fixture should have 5 rows")
    report = stars_audit.audit(rows)
    check(report["summary"] == {"total": 5, "ok": 2, "thin": 2, "missing": 1}, f"bad summary {report['summary']}")
    by_name = {item["framework"]: item for item in report["items"]}
    check(by_name["Alpha"]["status"] == "ok", "Alpha should be ok")
    check(by_name["Beta"]["status"] == "thin", "Beta should be thin")
    check(by_name["Gamma"]["status"] == "missing", "Gamma should be missing")
    check(by_name["Delta"]["status"] == "ok", "Delta at 100 should be ok")
    check(by_name["Epsilon"]["status"] == "thin", "Epsilon at 99 should be thin")
    md = stars_audit.render_markdown(report)
    check("# Framework Stars Audit" in md and "Gamma | 0 | missing" in md, "markdown output incomplete")
    parsed = json.loads(stars_audit.render_json(report))
    check(parsed["summary"]["total"] == 5, "json output incomplete")
    buf = StringIO()
    with redirect_stdout(buf):
        code = stars_audit.main(["--input", str(HERE / "frameworks.csv"), "--format", "json"])
    check(code == 0, "CLI should exit 0 without --strict")
    check(json.loads(buf.getvalue())["summary"]["missing"] == 1, "CLI json output wrong")
    buf2 = StringIO()
    with redirect_stdout(buf2):
        strict_code = stars_audit.main(["--input", str(HERE / "frameworks.csv"), "--strict"])
    check(strict_code == 2, "CLI --strict should exit 2 on thin/missing")
    expect_validation_error("name,stars,source_url\nA,1,https://example.com/a\n", "bad header")
    expect_validation_error("framework,stars,source_url\nA,-1,https://example.com/a\n", "negative stars")
    expect_validation_error("framework,stars,source_url\nA,1.5,https://example.com/a\n", "fractional stars")
    expect_validation_error("framework,stars,source_url\nA,1,ftp://example.com/a\n", "non-http url")
    expect_validation_error("framework,stars,source_url\nA,1,https://example.com/a\na,2,https://example.com/b\n", "duplicate")
    expect_validation_error("framework,stars,source_url\n,1,https://example.com/a\n", "missing framework")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(run_tests())
