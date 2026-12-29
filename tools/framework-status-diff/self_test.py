"""Self-test: imports status_diff, checks diffing and rendering."""
import csv
import json
import sys
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import status_diff


def main():
    snapshots = status_diff.load_combined(Path(__file__).with_name("snapshots.csv"))
    assert list(snapshots.keys()) == ["before", "after"], snapshots
    entries = status_diff.diff_rows(snapshots["before"], snapshots["after"])
    by_name = {e["framework"]: e for e in entries}
    assert by_name["AutoGen"] == {"framework": "AutoGen", "before": "maintenance", "after": "archived", "change": "changed"}, entries
    assert by_name["LangGraph"]["change"] == "unchanged", entries
    assert by_name["Microsoft Agent Framework"]["change"] == "added" and by_name["Microsoft Agent Framework"]["before"] == "", entries
    assert by_name["Semantic Kernel"]["change"] == "removed" and by_name["Semantic Kernel"]["after"] == "", entries
    assert status_diff.summarize(entries) == {"added": 1, "removed": 1, "changed": 1, "unchanged": 1}
    md = status_diff.render_markdown(entries)
    assert md.startswith("| framework | before | after | change |")
    assert "| AutoGen | maintenance | archived | changed |" in md, md
    assert "Summary: added=1, removed=1, changed=1, unchanged=1" in md
    changes_only = status_diff.render_markdown(entries, include_unchanged=False)
    assert "LangGraph" not in changes_only and "AutoGen" in changes_only
    parsed = json.loads(status_diff.render_json(entries, include_unchanged=False))
    assert parsed["summary"]["changed"] == 1 and len(parsed["entries"]) == 3, parsed
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        before_file = root / "before.csv"
        after_file = root / "after.csv"
        with before_file.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=status_diff.FIELDS)
            writer.writeheader()
            writer.writerows(snapshots["before"])
        with after_file.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=status_diff.FIELDS)
            writer.writeheader()
            writer.writerows(snapshots["after"])
        loaded = status_diff.load_rows(before_file)
        assert status_diff.diff_rows(loaded, status_diff.load_rows(after_file)) == entries
        assert status_diff.main([str(before_file), str(after_file), "--format", "markdown"]) == 0
        assert status_diff.main(["--combined", str(Path(__file__).with_name("snapshots.csv")), "--changes-only"]) == 0
        assert status_diff.main([str(before_file)]) == 1
        assert status_diff.main([str(root / "missing.csv"), str(after_file)]) == 1
    for rows, label in [([{"framework": "A", "status": "x"}, {"framework": "A", "status": "y"}], "duplicate"), ([{"framework": "", "status": "x"}], "empty"), ([{"framework": "A", "status": ""}], "missing")]:
        errors = status_diff.validate(rows, label)
        assert errors, (rows, label)
    try:
        status_diff.render(entries, "xml")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown format should raise")
    try:
        status_diff.load_rows(Path(__file__).with_name("snapshots.csv"))
    except ValueError:
        pass
    else:
        raise AssertionError("combined header should fail two-file loader")
    assert StringIO
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
