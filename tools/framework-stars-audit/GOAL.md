# GOAL

Wrap tools/framework-stars-audit/ as its app page without changing tool code.

- app/index.html: standalone browser page running the stars logic (exact header framework,stars,source_url; required fields; http(s) URL; non-negative integer stars; case-insensitive duplicates; ok >=100, thin <100, missing 0).
- app/fixtures/sample/frameworks.csv: sample taken from the tool self-test fixture.
- app/agent-app.json: manifest for the app page.

Do not touch tools/framework-testing-audit/ or any parked/held tool.
Existing tool self-test passed in HivemindOS; browser page is untested in a live browser.
