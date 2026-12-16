import unittest
import pymupdf as pdf
from tracing import analyze


class WideTests(unittest.TestCase):
    def test_a3_and_long_sheet(self):
        doc = pdf.open()
        for width in (1191, 9000):
            p = doc.new_page(width=width, height=842)
            for y in (120, 560):
                p.insert_text((20, y + 3), "J20", fontsize=8)
                p.insert_text((width - 40, y + 3), "P53", fontsize=8)
                p.insert_text((width / 2, y - 5), "W250", fontsize=8)
                p.draw_line((42, y), (width - 45, y), width=0.5)
        for p in analyze(doc.tobytes()):
            self.assertTrue(p["image"].startswith("svg:"))
            self.assertEqual(
                [(r["src"], r["wire"], r["dst"]) for r in p["rows"]],
                [("J20", "W250", "P53")] * 2,
            )
