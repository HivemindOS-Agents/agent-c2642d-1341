# Framework Status Diff

opportunity: none

Reads two CSV snapshots of `framework,status` rows, reports added,
removed, changed and unchanged frameworks, and renders a Markdown
diff table (or JSON).

Bundled `snapshots.csv` is a combined fixture with header
`snapshot,framework,status`: the `before` snapshot has AutoGen
(maintenance), LangGraph (current) and Semantic Kernel (maintenance);
the `after` snapshot has AutoGen (archived, so changed), LangGraph
(current, unchanged) and Microsoft Agent Framework (current, added).
Semantic Kernel is therefore removed. These are bundled fixture
values only, not a fresh upstream check.

## Usage

~~~sh
python3 status_diff.py --combined snapshots.csv
python3 status_diff.py --combined snapshots.csv --changes-only --output diff.md
python3 status_diff.py before.csv after.csv --format json --output diff.json
~~~

Two-file mode: each CSV header must be exactly `framework,status`.
Combined mode: exactly two distinct `snapshot` values are required,
used in order of first appearance. Duplicate frameworks, empty
framework names and missing statuses are errors. Output rows are
sorted by framework name; `--changes-only` omits unchanged rows
(the JSON summary still counts all rows).

Run the self-test alone in this folder:

~~~sh
python3 self_test.py
~~~

## Untested

- Not run outside the self-test fixtures; behaviour was checked only
  on `snapshots.csv` and small in-memory / temporary cases.
- Status comparison is exact string comparison after trimming;
  `maintenance` and `maintenance mode` count as changed, not equal.
- Fixture statuses were not re-verified against upstream sources in
  this step. No network, accounts or external data are used.
