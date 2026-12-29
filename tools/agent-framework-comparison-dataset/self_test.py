"""Self-test: imports comparison, checks rendering and validation."""
import csv
import json
import sys
from io import StringIO
from pathlib import Path

import comparison


def rows():
    return comparison.load_rows(Path(__file__).with_name("frameworks.csv"))


def main():
    data = rows()
    assert len(data) == 4, data
    assert comparison.validate(data) == [], comparison.validate(data)
    md = comparison.render(data, "markdown")
    assert md.startswith("| framework |")
    assert "| AutoGen | archived / maintenance | Microsoft Agent Framework |" in md, md
    assert "Semantic Kernel" in md and "source_note" in md
    out_csv = comparison.render(data, "csv")
    parsed = list(csv.DictReader(StringIO(out_csv)))
    assert [r["framework"] for r in parsed] == [r["framework"] for r in data]
    parsed_json = json.loads(comparison.render(data, "json"))
    assert parsed_json[0]["successor"] == "Microsoft Agent Framework"
    bad = [dict(r) for r in data]
    bad[0]["source_note"] = ""
    assert any("source_note" in e for e in comparison.validate(bad))
    bad2 = [dict(r) for r in data]
    bad2[0]["successor"] = "LangGraph"
    assert any("successor" in e for e in comparison.validate(bad2))
    try:
        comparison.render(data, "xml")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown format should raise")
    assert comparison.main([str(Path(__file__).with_name("frameworks.csv")), "--format", "markdown"]) == 0
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
