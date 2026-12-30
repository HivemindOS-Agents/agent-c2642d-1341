# GOAL

Wrap tools/framework-version-audit/ as its app page without changing tool code.

- app/index.html: standalone browser page running the version logic (exact header framework,has_version,version,source_url; required fields; http(s) URL; boolean has_version true/false, yes/no, 1/0; case-insensitive duplicates; flags missing-version when has_version=true and version empty, inconsistent when has_version=false and version present; undocumented rows not flagged).
- app/fixtures/sample/frameworks.csv: sample taken from the tool fixture.
- app/agent-app.json: manifest for the app page.

Do not touch tools/framework-testing-audit/ or any parked/held tool.
Existing tool self-test passed in HivemindOS; browser page is untested in a live browser.
