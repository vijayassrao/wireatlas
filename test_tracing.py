import unittest
from unittest.mock import patch
import pymupdf as pdf
from sample import sample
from tracing import analyze, routes, match


class TestTracing(unittest.TestCase):
    def test_all_training_connections(self):
        pages = analyze(sample())
        self.assertEqual(len(pages), 2)
        for n, page in enumerate(pages, 1):
            self.assertEqual(
                [(r["wire"], r["src"], r["dst"]) for r in page["rows"]],
                [
                    (f"W-{k}", f"J{k}", f"P{k+20}")
                    for k in range(100 * n + 1, 100 * n + 8)
                ],
            )
            self.assertEqual(len(page["rows"][1]["path"]), 4)

    def test_crossing(self):
        lines = [((0, 5), (10, 5)), ((5, 0), (5, 10))]
        self.assertEqual(len(list(routes(lines, 1))), 2)

    def test_branch_is_omitted(self):
        self.assertEqual(
            list(routes([((0, 0), end) for end in [(8, 0), (0, 8), (-8, 0)]], 1)), []
        )

    def test_tall_route(self):
        (row,) = match(
            [((50, 800), (50, 40))],
            [
                (40, 10, 60, 30, "X1"),
                (40, 810, 60, 830, "X2"),
                (55, 400, 85, 420, "NET12"),
            ],
        )
        self.assertEqual((row["src"], row["dst"], row["wire"]), ("X1", "X2", "NET12"))

    def test_missing_ocr(self):
        with pdf.open(stream=sample()) as doc:
            png = doc[0].get_pixmap().tobytes()
        with patch("tracing.subprocess.run", side_effect=FileNotFoundError):
            (page,) = analyze(png)
        self.assertIn("unavailable", page["mode"])
        self.assertFalse(page["rows"])


if __name__ == "__main__":
    unittest.main()
