import unittest
from unittest.mock import patch
from inventory import inventory
from tracing import analyze
from sample import split_example


class SelectionTests(unittest.TestCase):
    def test_only_requested_pages(self):
        raw = split_example()
        with patch(
            "tracing.raster", side_effect=AssertionError("Unselected prose was OCRed")
        ):
            pages = analyze(raw, selected=[2, 4])
        self.assertEqual([p["number"] for p in pages], [2, 4])
        self.assertEqual([len(p["rows"]) for p in pages], [2, 2])
        self.assertEqual(pages[0]["rows"][0]["dst"], pages[1]["rows"][0]["src"])

    def test_suggestions(self):
        items = inventory(split_example())
        self.assertEqual([p["number"] for p in items if p["likely"]], [2, 4])

    def test_invalid_selection(self):
        for s in [[], [1, 1], [5], [0], [True], ["2"]]:
            with self.assertRaises(ValueError):
                analyze(split_example(), selected=s)
