import unittest

from chunker.split import chunk_text


class OverlapEdgeTest(unittest.TestCase):
    def test_zero_overlap_has_no_repeats(self):
        text = "Alpha one. Beta two. Gamma three. Delta four."
        chunks = chunk_text(text, size=22, overlap=0)
        self.assertGreater(len(chunks), 1)
        self.assertEqual(len(chunks), len(set(chunk.text for chunk in chunks)))

    def test_whitespace_only_returns_nothing(self):
        self.assertEqual(chunk_text("  \n\t ", size=50, overlap=5), [])


if __name__ == "__main__":
    unittest.main()
