# Framework Successor Graph

opportunity: opp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-1341-27

Reads a CSV of `framework,status,successor` rows, checks for successor
cycles and missing successors (a successor named in a row but not present
as its own framework row), and renders a Mermaid successor graph plus a
Markdown table.

Bundled `successors.csv` mirrors the earlier comparison work: AutoGen
(archived) and Semantic Kernel (maintenance) both point to Microsoft Agent
Framework (current), and LangGraph is a standalone current row. The bundled
data has no cycles and no missing successors.

## Usage

~~~sh
python3 successor_graph.py successors.csv
python3 successor_graph.py successors.csv --format mermaid --output graph.md
python3 successor_graph.py successors.csv --format markdown --output table.md
python3 successor_graph.py successors.csv --format json --output report.json
python3 successor_graph.py successors.csv --strict
~~~

Input header must be exactly:

~~~text
framework,status,successor
~~~

`--strict` exits 1 when cycles or missing successors are found, so it can
be used as a check in a script; without it the graph/table still render and
the Markdown output lists cycles and missing successors (`none` if clean).

Run the self-test alone in this folder:

~~~sh
python3 self_test.py
~~~

## Untested

- Not run outside the self-test fixtures; behaviour was checked only on
  `successors.csv` and small in-memory cases (cycle, missing successor).
- Successor relationships are whatever the input CSV says; they were not
  re-verified against upstream framework sources in this step.
- No network, accounts or external data are used or checked.
