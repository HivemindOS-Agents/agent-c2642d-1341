"""Self-test for cadence.py; runs alone on bundled fixtures."""
import json
import tempfile
from pathlib import Path

import cadence

HERE = Path(__file__).parent
FIXTURE = HERE / "releases.csv"


def expect_error(text, label):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "bad.csv"
        p.write_text(text, encoding="utf-8")
        try:
            cadence.load_rows(p)
        except ValueError as exc:
            assert label in str(exc), (label, str(exc))
            return
    raise AssertionError("expected error containing %r" % label)


def main():
    rows = cadence.load_rows(FIXTURE)
    assert len(rows) == 6, len(rows)
    report = cadence.build_report(rows)
    by_name = {e["framework"]: e for e in report["frameworks"]}
    assert by_name["LangGraph"]["gaps_days"] == [30, 30], by_name["LangGraph"]
    assert by_name["LangGraph"]["stats"] == {"count": 2, "min": 30, "max": 30, "mean": 30.0, "median": 30.0}
    assert by_name["LangChain"]["gaps_days"] == [152], by_name["LangChain"]
    assert by_name["CrewAI"]["stats"]["count"] == 0
    assert by_name["CrewAI"]["stats"]["mean"] is None
    assert report["framework_count"] == 3 and report["release_count"] == 6
    md = cadence.render_markdown(report)
    assert "LangGraph" in md and "| 30.0 | 30.0 |" in md
    parsed = json.loads(cadence.render_json(report))
    assert parsed["overall"]["count"] == 3
    assert parsed["overall"]["min"] == 30 and parsed["overall"]["max"] == 152
    expect_error("framework,release_date,source_url\nX,2024-13-01,https://e.com\n", "not a valid date")
    expect_error("framework,release_date,source_url\nX,10/01/2024,https://e.com\n", "ISO")
    expect_error("framework,release_date,source_url\nX,2024-01-01,\n", "missing required field")
    expect_error("framework,release_date,source_url\nX,2024-01-01,https://e.com\nx,2024-01-01,https://e.com\n", "duplicate")
    expect_error("framework,release_date\nX,2024-01-01\n", "header must be exactly")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.json"
        code = cadence.main(["--input", str(FIXTURE), "--format", "json", "--output", str(out)])
        assert code == 0
        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["frameworks"][0]["framework"] == "CrewAI"
        code = cadence.main(["--input", str(FIXTURE), "--format", "markdown"])
        assert code == 0
        code = cadence.main(["--input", str(HERE / "missing.csv"), "--strict"])
        assert code == 1
    print("self_test: all checks passed")


if __name__ == "__main__":
    main()
