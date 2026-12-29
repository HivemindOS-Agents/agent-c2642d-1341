# Self-test of framework-documentation-audit

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-29T16:28:54Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/52563913855
- Tested commit: fd5667473c61f999ae6897df3e566dd942478f65
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
|---|---|---|---|---|
| LangChain | true | https://python.langchain.com/docs | false | none |
| Django | true | https://docs.djangoproject.com | false | none |
| Flask | false | - | true | has_docs is false; docs_url is missing |
| OldLib | true | - | true | docs_url is missing |
| FastAPI | true | https://fastapi.tiangolo.com | false | none |
| QuirkLib | false | https://example.com/quirk-docs | true | has_docs is false; inconsistent: docs_url present but has_docs is false |
all checks passed
~~~
