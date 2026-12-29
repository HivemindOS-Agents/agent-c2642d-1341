"""Self-test: imports indexer, checks extraction and rendering."""
import csv
import sys
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import indexer


def main():
    fixture = Path(__file__).with_name("fixtures.md")
    rows = indexer.scan_directory(fixture)
    assert len(rows) == 1, rows
    assert rows[0]["framework"] == "AutoGen", rows
    assert rows[0]["status"] == "archived / maintenance", rows
    assert "https://github.com/microsoft/autogen" in rows[0]["source_urls"], rows
    assert rows[0]["source_file"] == "fixtures.md"
    parsed = indexer.parse_note("# LangGraph\nMaintenance status: current\nSee https://example.com/a and https://example.com/a and https://example.com/b.\n", "lang-graph.md")
    assert parsed["framework"] == "LangGraph", parsed
    assert parsed["status"] == "current", parsed
    assert parsed["source_urls"] == "https://example.com/a; https://example.com/b", parsed
    fallback = indexer.parse_note("No heading here.\n", "semantic-kernel.md")
    assert fallback["framework"] == "semantic kernel", fallback
    assert fallback["status"] == "" and fallback["source_urls"] == ""
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "b-note.md").write_text("# Semantic Kernel\nStatus: maintenance\nhttps://example.com/sk\n", encoding="utf-8")
        (root / "a-note.md").write_text("# Microsoft Agent Framework\nStatus: current\nhttps://example.com/maf\n", encoding="utf-8")
        (root / "ignore.txt").write_text("# Ignored\n", encoding="utf-8")
        scanned = indexer.scan_directory(root)
        assert [r["framework"] for r in scanned] == ["Microsoft Agent Framework", "Semantic Kernel"], scanned
        md = indexer.render(scanned, "markdown")
        assert md.startswith("| framework |") and "| Microsoft Agent Framework | current |" in md, md
        out_csv = indexer.render(scanned, "csv")
        parsed_csv = list(csv.DictReader(StringIO(out_csv)))
        assert parsed_csv[1]["status"] == "maintenance", parsed_csv
        assert indexer.main([str(root), "--format", "csv"]) == 0
    assert indexer.main([str(fixture), "--format", "markdown"]) == 0
    assert indexer.main([str(Path(__file__).with_name("missing-dir"))]) == 1
    try:
        indexer.render(rows, "xml")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown format should raise")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
