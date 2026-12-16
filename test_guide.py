"""Keep the public guide, embedded articles and context buttons in sync."""

import json
import re
import unittest
from pathlib import Path

from app import render_index


class GuideTests(unittest.TestCase):
    def setUp(self):
        self.guide = (
            Path(__file__)
            .with_name("docs")
            .joinpath("GUIDE.md")
            .read_text(encoding="utf-8")
        )
        self.html = render_index().decode()

    def test_local_copy_matches_public_guide(self):
        value = self.html.split("const guide = ", 1)[1]
        self.assertEqual(json.JSONDecoder().raw_decode(value)[0], self.guide)
        self.assertNotIn("__GUIDE_TEXT__", self.html)

    def test_each_shortcut_opens_one_answer(self):
        titles = re.findall(r"^### (.+)$", self.guide.lower(), re.M)
        shortcuts = re.findall(r'data-help="([^"]+)"', self.html)
        self.assertGreaterEqual(len(shortcuts), 5)
        for shortcut in shortcuts:
            with self.subTest(shortcut=shortcut):
                self.assertEqual(sum(shortcut in t for t in titles), 1)

    def test_tour_targets_exist(self):
        steps = self.html.split("const steps = [", 1)[1].split("];", 1)[0]
        targets = re.findall(r'"#(\w+)"', steps)
        self.assertEqual(len(targets), 5)
        for target in targets:
            self.assertEqual(self.html.count(f'id="{target}"'), 1)
