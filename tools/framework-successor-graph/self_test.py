"""Self-test: imports successor_graph, checks graph, table and checks."""
import json
import sys
from pathlib import Path

import successor_graph


def main():
    rows = successor_graph.load_rows(Path(__file__).with_name("successors.csv"))
    assert len(rows) == 4, rows
    assert successor_graph.find_cycles(rows) == []
    assert successor_graph.find_missing(rows) == []
    assert successor_graph.validate(rows) == [], successor_graph.validate(rows)
    mermaid = successor_graph.render_mermaid(rows)
    assert mermaid.startswith("```mermaid") and "graph TD" in mermaid
    assert "F0 --> F2" in mermaid, mermaid
    assert "F1 --> F2" in mermaid, mermaid
    md = successor_graph.render_markdown(rows)
    assert "| AutoGen | archived | Microsoft Agent Framework |" in md, md
    assert "Cycles: none" in md and "Missing successors: none" in md
    report = json.loads(successor_graph.render(rows, "json"))
    assert report["cycles"] == [] and report["missing_successors"] == []
    cyclic = [{"framework": "A", "status": "old", "successor": "B"}, {"framework": "B", "status": "old", "successor": "A"}]
    assert successor_graph.find_cycles(cyclic) == [["A", "B", "A"]], successor_graph.find_cycles(cyclic)
    assert any("cycle" in e for e in successor_graph.validate(cyclic))
    missing = [{"framework": "A", "status": "archived", "successor": "Ghost"}]
    assert successor_graph.find_missing(missing) == [{"framework": "A", "successor": "Ghost"}]
    assert "missing" in successor_graph.render_mermaid(missing), successor_graph.render_mermaid(missing)
    try:
        successor_graph.render(rows, "xml")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown format should raise")
    assert successor_graph.main([str(Path(__file__).with_name("successors.csv")), "--format", "markdown"]) == 0
    assert successor_graph.main([str(Path(__file__).with_name("successors.csv")), "--strict"]) == 0
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
