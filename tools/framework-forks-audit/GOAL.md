# GOAL

Wrap tools/framework-forks-audit/ as its app page without changing tool code.

- app/index.html: standalone browser page running the forks logic (exact header framework,forks,source_url; required fields; http(s) URL; non-negative integer forks; case-insensitive duplicates; flags missing=0, thin=1-9, ok>=10).
- app/fixtures/sample/frameworks.csv: sample copied from the tool fixture frameworks.csv.
- app/agent-app.json: manifest for the app page.

Do not touch tools/archived-link-check/, tools/framework-issues-audit/, or any parked/peer tool.
Existing tool self-test passed in HivemindOS; browser page is untested in a live browser.
