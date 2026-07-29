import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from chunker.cli import main
from chunker.split import chunk_text, split_sentences
from chunker.store import connect, load_chunks, save_chunks


class SplitSentencesTest(unittest.TestCase):
    def test_splits_on_terminators(self):
        self.assertEqual(split_sentences("One. Two! Three?"), ["One.", "Two!", "Three?"])

    def test_keeps_closing_quotes(self):
        self.assertEqual(
            split_sentences('He said "stop." Then left.'),
            ['He said "stop."', "Then left."],
        )

    def test_empty_text_has_no_sentences(self):
        self.assertEqual(split_sentences("   "), [])


class ChunkTextTest(unittest.TestCase):
    def test_respects_size(self):
        text = " ".join(f"Sentence number {i}." for i in range(200))
        chunks = chunk_text(text, size=200, overlap=50)
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk.text), 200)

    def test_overlap_repeats_context(self):
        text = "Alpha one. Beta two. Gamma three. Delta four."
        chunks = chunk_text(text, size=22, overlap=12)
        self.assertGreater(len(chunks), 1)
        joined = " ".join(chunk.text for chunk in chunks)
        self.assertIn("Beta two.", joined)
        self.assertIn("Delta four.", joined)

    def test_rejects_bad_overlap(self):
        with self.assertRaises(ValueError):
            chunk_text("Text.", size=10, overlap=10)

    def test_empty_text_returns_no_chunks(self):
        self.assertEqual(chunk_text("", size=100, overlap=10), [])


class StoreTest(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "chunks.sqlite3"
            conn = connect(db)
            chunks = chunk_text("Alpha. Beta. Gamma.", size=8, overlap=0)
            self.assertGreaterEqual(save_chunks(conn, "notes.txt", chunks), 1)
            rows = load_chunks(conn, "notes.txt")
            conn.close()
            self.assertEqual(len(rows), len(chunks))
            self.assertEqual(rows[0][2], chunks[0].text)

    def test_resave_replaces_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "chunks.sqlite3"
            conn = connect(db)
            save_chunks(conn, "notes.txt", chunk_text("One. Two. Three.", size=8, overlap=0))
            first = len(load_chunks(conn, "notes.txt"))
            save_chunks(conn, "notes.txt", chunk_text("One.", size=8, overlap=0))
            second = len(load_chunks(conn, "notes.txt"))
            conn.close()
            self.assertLess(second, first)


class CliTest(unittest.TestCase):
    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "notes.txt"
            src.write_text("One. Two. Three.", encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = main([str(src), "--size", "12", "--overlap", "4", "--json"])
            self.assertEqual(code, 0)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["source"], str(src))
            self.assertTrue(payload["chunks"])

    def test_missing_file_returns_two(self):
        self.assertEqual(main(["/nonexistent/notes.txt"]), 2)

    def test_bad_overlap_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "notes.txt"
            src.write_text("One. Two.", encoding="utf-8")
            self.assertEqual(main([str(src), "--size", "10", "--overlap", "10"]), 2)


if __name__ == "__main__":
    unittest.main()
