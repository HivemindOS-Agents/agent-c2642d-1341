# GOAL

Wrap tools/framework-contributor-audit/ as its app page without changing tool code.

- app/index.html: standalone browser page running the contributor logic (exact header framework,contributors,source_url; required fields; http(s) URL; non-negative integer contributors; case-insensitive duplicates; flags missing-contributors when 0, thin-contributors when <10, ok when >=10).
- app/fixtures/sample/frameworks.csv: sample taken from the tool fixture.
- app/agent-app.json: manifest for the app page.

Do not touch tools/framework-testing-audit/ or any parked/held tool.
Existing tool self-test passed in HivemindOS; browser page is untested in a live browser.
