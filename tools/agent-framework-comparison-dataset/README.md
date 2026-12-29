# Agent Framework Comparison Dataset

opportunity: opp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-1341-26

Generates one sourced row per framework from a CSV, so a comparison table
states maintenance status and successor instead of burying them in prose.

Rows (frameworks.csv): AutoGen (archived/maintenance, successor Microsoft
Agent Framework), Microsoft Agent Framework (current successor),
Semantic Kernel (maintenance mode), LangGraph (current). Every row carries
a `source_note`; the tool rejects rows missing it, duplicate frameworks,
AutoGen not labelled archived, or AutoGen successor not Microsoft Agent
Framework.

## Usage

~~~sh
python3 comparison.py frameworks.csv
python3 comparison.py frameworks.csv --format csv --output table.csv
python3 comparison.py frameworks.csv --format json --output table.json
~~~

Input header must be exactly:

~~~text
framework,maintenance_status,successor,primary_use,source_note
~~~

Run the self-test alone in this folder:

~~~sh
python3 self_test.py
~~~

## Untested

- Not run outside the self-test fixtures; rendering was checked only on
  frameworks.csv sample data.
- The LangGraph row's source note and its status as the fourth covered
  framework could not be confirmed from the earlier results available;
  re-verify it against its research note before relying on that row.
- No network, accounts or external framework data are used or checked.
