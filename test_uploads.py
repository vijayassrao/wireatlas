"""Synthetic multi-page and raster regression tests."""

import unittest
import pymupdf as pdf
from tracing import analyze
from sample import sample


class UploadTests(unittest.TestCase):
    def test_venn_pages_and_image(self):
        with pdf.open() as doc:
            doc.new_page()
            page = doc.new_page()
            for x in (200, 330):
                page.draw_circle((x, 320), 110, width=2)
            png = page.get_pixmap().tobytes()
            empty, diagram = analyze(doc.tobytes(), venn=True)
        self.assertEqual(empty["rows"], [])
        for result in (diagram, analyze(png, venn=True)[0]):
            (pair,) = result["rows"]
            self.assertEqual(len(pair["circles"]), 2)
            self.assertAlmostEqual(
                pair["circles"][0][0] / result["width"], 200 / 595, delta=0.02
            )

    def test_unconnected_circles(self):
        with pdf.open() as doc:
            page = doc.new_page()
            for x in (130, 450):
                page.draw_circle((x, 320), 80, width=2)
            self.assertEqual(analyze(doc.tobytes(), venn=True)[0]["rows"], [])

    def test_cover_does_not_shift_page_numbers(self):
        with pdf.open(stream=sample()) as doc:
            cover = doc.new_page(pno=0)
            cover.insert_text((30, 50), "Cover A1")
            cover.draw_line((10, 100), (100, 100))
            pages = analyze(doc.tobytes())
        self.assertEqual([len(p["rows"]) for p in pages], [0, 7, 7])
