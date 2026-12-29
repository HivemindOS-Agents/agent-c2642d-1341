# Framework Note Indexer

opportunity: none

Scans bundled Markdown research-note fixtures, extracts the framework
name, status wording and source URLs from each note, and outputs a
Markdown index table or a CSV.

Extraction rules (local text only, no network):

- Framework: the first `#` heading; if none, the filename stem with
  hyphens/underscores replaced by spaces.
- Status: the first line matching `Status:` or `Maintenance status:`
  (case-insensitive); empty if absent.
- Source URLs: every `http://` / `https://` URL in the note, de-duplicated
  in order of appearance and joined with `; ` in output.
- `source_file`: the note filename.

Bundled `fixtures.md` is one sample note (AutoGen, archived / maintenance,
two source URLs). Scanning a directory reads its `*.md` files in sorted
filename order.

## Usage

~~~sh
python3 indexer.py fixtures.md
python3 indexer.py notes/ --format markdown --output index.md
python3 indexer.py notes/ --format csv --output index.csv
~~~

Input may be a single Markdown file or a directory of Markdown notes.

Run the self-test alone in this folder:

~~~sh
python3 self_test.py
~~~

## Untested

- Not run outside the self-test fixtures; extraction was checked only on
  `fixtures.md` and small in-memory / temporary notes.
- Heading/status heuristics may miss notes that word status differently
  or put the framework name only in prose; such notes yield empty fields
  rather than a guessed value.
- Fixture wording and URLs were not re-verified against upstream sources
  in this step. No network, accounts or external data are used.
