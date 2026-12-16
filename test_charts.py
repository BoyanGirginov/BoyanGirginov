"""Run with python -m unittest -v from the repository root."""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

import charts


class ReturnTests(unittest.TestCase):
    def setUp(self):
        self.periods = charts.read_returns()

    def test_return_gaps(self):
        gaps = {row.year: row.gap for row in self.periods}
        self.assertEqual(len(gaps), 61)
        self.assertEqual(max(gaps, key=gaps.get), 1976)
        self.assertEqual(gaps[1976], Decimal("105.7"))
        self.assertEqual(min(gaps, key=gaps.get), 1999)
        self.assertEqual(gaps[1999], Decimal("-40.9"))
        self.assertEqual(gaps[2008], Decimal("5.2"))

    def test_win_counts(self):
        down = [row for row in self.periods if row.index < 0]
        self.assertEqual(len(down), 13)
        self.assertEqual(sum(r.gap > 0 for r in down), 11)
        self.assertEqual([r.year for r in down if r.gap < 0], [1974, 1990])
        self.assertEqual(sum(r.gap > 0 for r in self.periods), 40)
        self.assertEqual(sum(r.gap < 0 for r in self.periods), 21)

    def test_missing_period(self):
        original = (charts.HERE / "returns.csv").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "short.csv"
            sample.write_text("\n".join(original.splitlines()[:-1]), encoding="utf-8")
            with self.assertRaises(ValueError):
                charts.read_returns(sample)

    def test_svg_files(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(charts, "HERE", Path(tmp)):
            charts.performance(self.periods)
            charts.wealth()
            charts.banks()
            for name in ("berkshire", "wealth", "banks"):
                root = ElementTree.parse(charts.HERE / (name + ".svg")).getroot()
                self.assertTrue(root.findtext("{*}title"))
                self.assertTrue(root.findtext("{*}desc"))
                if name == "berkshire":
                    bars = root.findall("{*}rect/{*}title")
                    self.assertEqual(len(bars), len(self.periods))


if __name__ == "__main__":
    unittest.main()
