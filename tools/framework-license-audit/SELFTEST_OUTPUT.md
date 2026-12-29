# Self-test of framework-license-audit

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-29T10:46:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/52503884428
- Tested commit: ee1140a02e40f92d1801fee6a91ad3e48804a16f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 63, in <module>
    sys.exit(main())
             ~~^^
  File "[redacted]", line 26, in main
    assert by_name["Example Unlisted Framework"]["missing_license"] is True
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
