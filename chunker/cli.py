"""Command line entry point for the chunker."""

import argparse
import json
import sys
from pathlib import Path

from .split import chunk_text
from .store import connect, save_chunks


def build_parser():
    """Build the argparse parser for the chunker command."""
    parser = argparse.ArgumentParser(
        prog="chunker",
        description="Split long text into overlapping sentence chunks.",
    )
    parser.add_argument("path", type=Path, help="input text file")
    parser.add_argument("--size", type=int, default=1200, help="target characters per chunk")
    parser.add_argument("--overlap", type=int, default=150, help="characters repeated in the next chunk")
    parser.add_argument("--db", type=Path, default=None, help="sqlite file for stored chunks")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    return parser


def main(argv=None):
    """Run the chunker and return a process exit code."""
    args = build_parser().parse_args(argv)
    try:
        text = args.path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"chunker: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    try:
        chunks = chunk_text(text, size=args.size, overlap=args.overlap)
    except ValueError as exc:
        print(f"chunker: {exc}", file=sys.stderr)
        return 2
    saved = 0
    if args.db is not None:
        conn = connect(args.db)
        try:
            saved = save_chunks(conn, str(args.path), chunks)
        finally:
            conn.close()
    if args.json:
        payload = {
            "source": str(args.path),
            "chunks": [chunk.text for chunk in chunks],
            "saved": saved,
        }
        print(json.dumps(payload, ensure_ascii=False))
    else:
        for chunk in chunks:
            print(f"[{chunk.index}] {len(chunk.text)} chars")
    return 0
