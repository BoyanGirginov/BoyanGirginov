"""Offline checks for the profile banner and the terminal animation."""

from collections import Counter
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

import knot


class KnotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.periods = knot.read_returns()
        cls.svg = knot.banner(cls.periods)
        cls.root = ElementTree.fromstring(cls.svg)

    def test_committed_header_matches_data(self):
        actual = (knot.HERE / "knot.svg").read_text(encoding="utf-8")
        self.assertEqual(self.svg, actual, "Run python knot.py --svg to refresh the banner")

    def test_closed_loops_and_winner_colors(self):
        counts = Counter()
        for year, angle, color, _ in knot.strands(self.periods):
            self.assertLess(math.dist(knot.project(0, angle), knot.project(math.tau, angle)), 1e-10)
            counts[color] += 1
            if year == 2008:
                self.assertEqual(color, knot.GREEN)
        self.assertEqual(counts, {knot.GREEN: 40, knot.CYAN: 21})

    def test_all_six_arcs_per_period_are_self_contained(self):
        paths = {node.get("id") for node in self.root.findall(".//{*}path[@id]")}
        self.assertEqual(paths, {f"y{p.year}-{i}" for p in self.periods for i in range(6)})
        visible = []
        for use in self.root.findall(".//{*}use"):
            ref = use.attrib["{http://www.w3.org/1999/xlink}href"]
            self.assertTrue(ref.startswith("#"))
            self.assertIn(ref[1:], paths)
            if use.get("class") != "trace":
                visible.append(ref[1:])
        self.assertCountEqual(visible, paths)

    def test_rotating_frame_fits_in_a_terminal(self):
        a = knot.frame(self.periods, self.periods[0], 80, 24)
        b = knot.frame(self.periods, self.periods[0], 80, 24, spin=.55)
        self.assertNotEqual(a, b)
        self.assertTrue(all(len(line) < 80 for line in a.splitlines()))
        self.assertLess(len(a.splitlines()), 24)

    def test_2008_example_works_offline_from_another_folder(self):
        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.run(
                [sys.executable, "-B", "-S", str(Path(knot.__file__).resolve()), "--year", "2008"],
                capture_output=True, text=True, timeout=5, cwd=cwd, check=True,
                env={**os.environ, "COLUMNS": "80", "LINES": "24"},
            )
        self.assertIn("2008   BRK -31.8%   S&P 500 -37.0%   gap +5.2 pp", proc.stdout)
        self.assertNotIn("\033", proc.stdout)


if __name__ == "__main__":
    unittest.main()
