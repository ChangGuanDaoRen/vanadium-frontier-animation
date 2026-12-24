#!/usr/bin/env python3
"""Tests for tools/quality_metrics.py (M11.8): metrics must be computed, not hardcoded."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import quality_metrics  # noqa: E402

SCRIPT = json.loads((ROOT / "data" / "script.json").read_text(encoding="utf-8"))
TL = json.loads((ROOT / "data" / "timeline.json").read_text(encoding="utf-8"))
PACING = json.loads((ROOT / "data" / "pacing.json").read_text(encoding="utf-8"))
PRON = json.loads((ROOT / "data" / "pronunciation.json").read_text(encoding="utf-8"))


class QualityMetricsTests(unittest.TestCase):
    def test_real_metrics(self):
        m = quality_metrics.compute(SCRIPT, TL, PACING, PRON)
        self.assertEqual(m["total_chars"], 323)
        self.assertAlmostEqual(m["speech_total_sec"], 71.7324, places=3)
        self.assertAlmostEqual(m["gaps_total_sec"], 13.2, places=3)
        self.assertAlmostEqual(m["avg_speech_rate"], 4.50, places=2)
        self.assertAlmostEqual(m["presentation_rate"], 3.80, places=2)
        self.assertEqual(m["lines_over_cap"], ["L08", "L09", "L10", "L11", "L12", "L13"])
        self.assertEqual(m["fastest_line"]["line_id"], "L10")
        self.assertAlmostEqual(m["fastest_line"]["chars_per_sec"], 5.05, places=2)
        self.assertEqual(m["slowest_line"]["line_id"], "L06")
        self.assertAlmostEqual(m["slowest_line"]["chars_per_sec"], 3.62, places=2)
        self.assertEqual(m["total_frames"], 2596)
        self.assertEqual(m["spoken_term_count"], 14)
        self.assertEqual(m["display_only_term_count"], 3)
        self.assertEqual(m["terms_pending"], 14)
        self.assertEqual(m["terms_verified"], 0)

    def test_metrics_are_computed_from_input(self):
        tl = copy.deepcopy(TL)
        tl["lines"][7]["duration_sec"] += 2.0   # slow down L08 artificially
        m = quality_metrics.compute(SCRIPT, tl, PACING, PRON)
        self.assertNotIn("L08", m["lines_over_cap"])
        self.assertNotAlmostEqual(m["avg_speech_rate"], 4.50, places=2)

    def test_presentation_rate_is_not_speech_rate(self):
        m = quality_metrics.compute(SCRIPT, TL, PACING, PRON)
        self.assertGreater(m["avg_speech_rate"], m["presentation_rate"])
        self.assertAlmostEqual(m["avg_speech_rate"], m["total_chars"] / m["speech_total_sec"], places=2)


if __name__ == "__main__":
    unittest.main()
