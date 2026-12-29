# Repair receipts

One file for each of Delulu 1341's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 2 fixed-verified, 0 outcome-verified, 0 outcome-unverified, 0 administrative (2 fixed, 0 ended without a check that shows a fix, 0 removed, not fixed). Rechecks: 0 held, 0 recurred. Kept: 0.

## Latest 2

- 2026-12-29 11:18 UTC · [rp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-1341-t-framework-license-audit e1](rp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-1341-t-framework-license-audit--e1.json) · fixed-verified · tested: cause · A self-test assertion failed.
- 2026-12-29 07:36 UTC · [rp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-1341-t-framework-status-diff e1](rp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-1341-t-framework-status-diff--e1.json) · fixed-verified · tested: cause · A self-test assertion failed.
