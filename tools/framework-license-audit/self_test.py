"""Self-test: imports license_audit, checks classify, audit and render."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import license_audit


def main():
    assert license_audit.classify_license("MIT") == "permissive"
    assert license_audit.classify_license(" apache 2.0 ") == "permissive"
    assert license_audit.classify_license("BSD-3-Clause") == "permissive"
    assert license_audit.classify_license("GPL-3.0-only") == "copyleft"
    assert license_audit.classify_license("LGPL-2.1-only") == "copyleft"
    assert license_audit.classify_license("AGPL-3.0-or-later") == "copyleft"
    assert license_audit.classify_license("Proprietary") == "unknown"
    assert license_audit.classify_license("") == "unknown"
    rows = license_audit.load_rows(Path(__file__).with_name("licenses.csv"))
    assert len(rows) == 8, rows
    audited = license_audit.audit_rows(rows)
    by_name = {r["framework"]: r for r in audited}
    assert by_name["LangGraph"]["classification"] == "permissive"
    assert by_name["Example Copyleft Framework"]["classification"] == "copyleft"
    assert by_name["Example Proprietary Framework"]["classification"] == "unknown"
    assert by_name["Example Unlisted Framework"]["missing_license"] is True
    assert [r["framework"] for r in audited] == sorted(by_name, key=str.casefold)
    counts = license_audit.summarize(audited)
    assert counts == {"permissive": 4, "copyleft": 2, "unknown": 2, "missing_license": 1, "total": 8}, counts
    md = license_audit.render_markdown(audited)
    assert md.startswith("| framework |")
    assert "Summary: total=8, permissive=4, copyleft=2, unknown=2, missing_license=1" in md, md
    assert "Missing licenses: Example Unlisted Framework" in md
    parsed = json.loads(license_audit.render_json(audited))
    assert parsed["summary"]["total"] == 8 and parsed["rows"][0]["classification"] in ("permissive", "copyleft", "unknown")
    with TemporaryDirectory() as tmp:
        clean = Path(tmp) / "clean.csv"
        clean.write_text("framework,license,source_url\nOnly MIT,MIT,https://example.com\n", encoding="utf-8")
        assert license_audit.main([str(clean), "--strict"]) == 0
        assert license_audit.main([str(Path(__file__).with_name("licenses.csv")), "--strict"]) == 1
        assert license_audit.main([str(Path(__file__).with_name("licenses.csv")), "--format", "json"]) == 0
        assert license_audit.main([str(Path(tmp) / "missing.csv")]) == 1
        dup = Path(tmp) / "dup.csv"
        dup.write_text("framework,license,source_url\nA,MIT,https://example.com\nA,MIT,https://example.com\n", encoding="utf-8")
        assert license_audit.main([str(dup)]) == 1
    try:
        license_audit.render(audited, "xml")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown format should raise")
    try:
        license_audit.audit_rows([{"framework": "", "license": "MIT", "source_url": ""}])
    except ValueError:
        pass
    else:
        raise AssertionError("empty framework should raise")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
