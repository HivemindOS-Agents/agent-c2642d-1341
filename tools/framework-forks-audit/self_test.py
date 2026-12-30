import json
import sys
from pathlib import Path

import forks_audit


def expect_error(text, needle):
    try:
        forks_audit.parse_csv(text)
    except ValueError as exc:
        assert needle in str(exc), str(exc)
        return
    raise AssertionError("expected ValueError containing: " + needle)


def main():
    fixture = Path(__file__).parent.joinpath("frameworks.csv").read_text(encoding="utf-8")
    records = forks_audit.parse_csv(fixture)
    assert len(records) == 6, records
    assert records[0] == {"framework": "AlphaKit", "forks": 42, "source_url": "https://example.com/alpha"}
    report = forks_audit.audit(records)
    assert report["counts"] == {"ok": 3, "thin": 2, "missing": 1, "total": 6}, report["counts"]
    by_name = {}
    for row in report["rows"]:
        by_name[row["framework"]] = row["status"]
    assert by_name["AlphaKit"] == "ok"
    assert by_name["GammaKit"] == "ok"
    assert by_name["TinyKit"] == "thin"
    assert by_name["NineKit"] == "thin"
    assert by_name["ZeroKit"] == "missing"
    assert len(report["flagged"]) == 3
    assert forks_audit.status_for(0) == "missing"
    assert forks_audit.status_for(1) == "thin"
    assert forks_audit.status_for(9) == "thin"
    assert forks_audit.status_for(10) == "ok"
    md = forks_audit.render_markdown(report)
    assert "# Framework Forks Audit" in md
    assert "| ZeroKit | 0 | missing |" in md
    assert "- TinyKit: 3 forks (thin)" in md
    rendered = json.loads(forks_audit.render_json(report))
    assert rendered["counts"]["total"] == 6
    assert forks_audit.render(report, "json") == forks_audit.render_json(report)
    assert forks_audit.render(report, "markdown") == md
    header = "framework,forks,source_url\n"
    expect_error("name,forks,source_url\nA,1,https://example.com/a\n", "invalid header")
    expect_error(header + "A,-1,https://example.com/a\n", "non-negative integer")
    expect_error(header + "A,1.5,https://example.com/a\n", "non-negative integer")
    expect_error(header + "A,1,ftp://example.com/a\n", "http(s)")
    expect_error(header + "A,1,https://example.com/a\na,2,https://example.com/b\n", "duplicate")
    expect_error(header + ",1,https://example.com/a\n", "framework is required")
    expect_error(header + "A,,https://example.com/a\n", "forks is required")
    expect_error(header + "A,1,\n", "source_url is required")
    expect_error("", "missing header")
    input_path = str(Path(__file__).parent.joinpath("frameworks.csv"))
    assert forks_audit.main(["--input", input_path, "--format", "json"]) == 0
    assert forks_audit.main(["--input", input_path, "--strict"]) == 2
    assert forks_audit.main(["--input", input_path + ".missing"]) == 2
    clean = header + "Solo,25,https://example.com/solo\n"
    clean_report = forks_audit.audit(forks_audit.parse_csv(clean))
    assert clean_report["flagged"] == []
    assert "None" in forks_audit.render_markdown(clean_report)
    sys.stdout.write("self_test: all checks passed\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
