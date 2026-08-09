# chunker-cli

Sentence-aware chunker for long documents. It walks a text file, splits on
sentence boundaries, and emits overlapping windows so no context is lost
between chunks.

## Quick start

```
python -m chunker notes.txt --size 1200 --overlap 150
```

Output lists one line per chunk:

```
[0] 1187 chars
[1] 1194 chars
[2] 642 chars
```

Pipe JSON into another tool:

```
python -m chunker notes.txt --size 800 --overlap 120 --json
```

## Options

| flag | default | meaning |
| --- | --- | --- |
| `path` | required | input text file |
| `--size` | 1200 | target max characters per chunk |
| `--overlap` | 150 | characters of trailing context repeated in the next chunk |
| `--db` | none | sqlite file that stores chunks per source |
| `--json` | off | emit one JSON object instead of a summary |

Exit codes: `0` success, `2` unreadable input or invalid size/overlap.

## Storage

`--db chunks.sqlite3` keeps every run addressable by source path:

```
sqlite3 chunks.sqlite3 "select chunk_index, chars from chunks order by chunk_index"
```

Re-running on the same source replaces its rows, so the table always mirrors
the current file.

## How it works

- `chunker/split.py` splits on `.`, `!`, or `?` followed by whitespace, keeping closing quotes attached.
- Chunks grow sentence by sentence until the next sentence would cross `--size`.
- Closing sentences of a full chunk are carried into the next one up to `--overlap`.
- A single sentence longer than `--size` is emitted alone rather than cut mid-word.
- Whitespace between sentences collapses to a single space.

## Development

```
python -m unittest discover -s tests -v
```

Layout: `chunker/cli.py` (argparse wiring), `chunker/split.py` (chunking),
`chunker/store.py` (sqlite schema), `tests/`.

## Limits

Overlap is measured in characters, not tokens; token counts differ per model.
Very short files produce a single chunk.
