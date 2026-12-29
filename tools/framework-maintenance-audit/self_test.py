"""Self-test: imports maintenance_audit, checks staleness and rendering."""
import json
import sys
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import maintenance_audit


def main():
    assert maintenance_audit.parse_date("2024-11-01") == date(2024, 11, 1)
    as_of = date(2026, 1, 1)
    rows = maintenance_audit.load_rows(Path(__file__).with_name("frameworks.csv"))
    assert len(rows) == 5, rows
    audited = maintenance_audit.audit_rows(rows, as_of)
    by_name = {r["framework"]: r for r in audited}
    assert by_name["LangGraph"]["stale"] is True and by_name["LangGraph"]["age_days"] == 426, audited
    assert by_name["Microsoft Agent Framework"]["stale"] is False and by_name["Microsoft Agent Framework"]["age_days"] == 32, audited
    assert by_name["CrewAI"]["stale"] is False, audited
    assert by_name["AutoGen"]["stale"] is False and by_name["Semantic Kernel"]["stale"] is False, audited
    assert [r["framework"] for r in audited] == ["Semantic Kernel", "AutoGen", "LangGraph", "CrewAI", "Microsoft Agent Framework"], audited
    counts = maintenance_audit.summarize(audited)
    assert counts == {"total": 5, "current": 3, "stale_current": 1, "maintenance": 1, "archived": 1, "deprecated": 0}, counts
    md = maintenance_audit.render_markdown(audited)
    assert md.startswith("| framework | status |")
    assert "Summary: total=5, current=3, stale_current=1" in md, md
    assert "Stale current frameworks: LangGraph" in md
    parsed = json.loads(maintenance_audit.render_json(audited, as_of))
    assert parsed["as_of"] == "2026-01-01" and parsed["summary"]["stale_current"] == 1, parsed
    boundary = maintenance_audit.audit_rows([{"framework": "Edge", "status": "current", "last_release_date": "2025-01-01", "source_url": "https://example.com"}], as_of)
    assert boundary[0]["age_days"] == 365 and boundary[0]["stale"] is False, boundary
    boundary2 = maintenance_audit.audit_rows([{"framework": "Edge", "status": "CURRENT", "last_release_date": "2024-12-31", "source_url": "https://example.com"}], as_of)
    assert boundary2[0]["age_days"] == 366 and boundary2[0]["stale"] is True and boundary2[0]["status"] == "current", boundary2
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        fixture = str(Path(__file__).with_name("frameworks.csv"))
        assert maintenance_audit.main([fixture, "--as-of", "2026-01-01", "--format", "json"]) == 0
        assert maintenance_audit.main([fixture, "--as-of", "2026-01-01", "--strict"]) == 1
        clean = root / "clean.csv"
        clean.write_text("framework,last_release_date,source_url,status\n", encoding="utf-8")
        assert maintenance_audit.main([str(clean)]) == 1
        fresh = root / "fresh.csv"
        fresh.write_text("framework,status,last_release_date,source_url\nFresh,current,2025-11-30,https://example.com\n", encoding="utf-8")
        assert maintenance_audit.main([str(fresh), "--as-of", "2026-01-01", "--strict"]) == 0
        assert maintenance_audit.main([str(root / "missing.csv")]) == 1
        assert maintenance_audit.main([fixture, "--as-of", "not-a-date"]) == 1
    for bad in [
        {"framework": "A", "status": "unknown", "last_release_date": "2024-01-01", "source_url": "https://example.com"},
        {"framework": "A", "status": "current", "last_release_date": "2024/01/01", "source_url": "https://example.com"},
        {"framework": "A", "status": "current", "last_release_date": "2024-02-30", "source_url": "https://example.com"},
        {"framework": "A", "status": "current", "last_release_date": "2024-01-01", "source_url": ""},
        {"framework": "", "status": "current", "last_release_date": "2024-01-01", "source_url": "https://example.com"},
    ]:
        assert maintenance_audit.validate([bad]), bad
    assert maintenance_audit.validate([{"framework": "A", "status": "current", "last_release_date": "2024-01-01", "source_url": "https://example.com"}, {"framework": "A", "status": "current", "last_release_date": "2024-01-01", "source_url": "https://example.com"}])
    try:
        maintenance_audit.audit_rows([{"framework": "Future", "status": "current", "last_release_date": "2027-01-01", "source_url": "https://example.com"}], as_of)
    except ValueError:
        pass
    else:
        raise AssertionError("future release date should raise")
    try:
        maintenance_audit.render(audited, as_of, "xml")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown format should raise")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
