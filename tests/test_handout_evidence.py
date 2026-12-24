#!/usr/bin/env python3
"""Tests for structured evidence validation of the handout and references (M11.5/M11.6)."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_handout      # noqa: E402
import build_references   # noqa: E402

EV = json.loads((ROOT / "data" / "evidence.json").read_text(encoding="utf-8"))
SCRIPT = json.loads((ROOT / "data" / "script.json").read_text(encoding="utf-8"))
SOURCES = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))


def ev_copy():
    return copy.deepcopy(EV)


def find(ev, eid):
    return next(e for e in ev if e["evidence_id"] == eid)


class HandoutEvidenceTests(unittest.TestCase):
    def test_real_data_passes(self):
        self.assertEqual(build_handout.validate_evidence(EV, SCRIPT, SOURCES), [])
        self.assertEqual(build_references.validate_sources_for_references(SOURCES, EV, SCRIPT), [])

    def test_wrong_value_in_E009_fails(self):
        ev = ev_copy(); find(ev, "E-009")["value"] = "6.01e-5"
        self.assertTrue(any("E-009" in e for e in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_wrong_unit_in_E009_fails(self):
        ev = ev_copy(); find(ev, "E-009")["unit"] = "cm²/s"
        self.assertTrue(any("E-009" in e for e in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_missing_E009_fails(self):
        ev = [e for e in ev_copy() if e["evidence_id"] != "E-009"]
        self.assertTrue(any("E-009" in e for e in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_cited_value_marked_direct_fails(self):
        ev = ev_copy()
        e = find(ev, "E-010")
        next(c for c in e["components"] if c["component_id"] == "E-010a")["basis"] = "direct_measurement"
        self.assertTrue(any("E-010" in e for e in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_water_ion_cited_component_marked_direct_fails(self):
        ev = ev_copy()
        e = find(ev, "E-008")
        next(c for c in e["components"] if c["component_id"] == "E-008b")["basis"] = "direct_measurement"
        self.assertTrue(any("E-008" in e for e in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_area_resistance_called_conductivity_fails(self):
        ev = ev_copy(); e = find(ev, "E-011"); e["claim"] = e["claim"] + "（质子电导率 0.015 Ω·cm²）"
        self.assertTrue(any("E-011" in x for x in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_single_cell_bound_conditions_required(self):
        ev = ev_copy(); find(ev, "E-012")["conditions"] = "NPBI@HEP 与 Nafion 212 对照；电流密度 80–200 mA/cm²"
        self.assertTrue(any("E-012" in x for x in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_wrong_source_id_fails(self):
        ev = ev_copy(); find(ev, "E-009")["source_id"] = "S-002"
        self.assertTrue(any("E-009" in x for x in build_handout.validate_evidence(ev, SCRIPT, SOURCES)))

    def test_derived_values_must_match_evidence_numbers(self):
        script = copy.deepcopy(SCRIPT)
        l10 = next(l for l in script["lines"] if l["line_id"] == "L10")
        l10["derived_values"][0]["numerator"] = 5.0e-5
        self.assertTrue(any("L10" in x for x in build_handout.validate_evidence(EV, script, SOURCES)))
        script2 = copy.deepcopy(SCRIPT)
        l11 = next(l for l in script2["lines"] if l["line_id"] == "L11")
        l11["derived_values"][0]["computed_value"] = 9.9
        self.assertTrue(any("L11" in x for x in build_handout.validate_evidence(EV, script2, SOURCES)))

    def test_L08_must_state_cited_values(self):
        script = copy.deepcopy(SCRIPT)
        l08 = next(l for l in script["lines"] if l["line_id"] == "L08")
        l08["tts_text"] = "三点六埃的孔小于水合离子；膜厚一点四微米。"
        self.assertTrue(any("L08" in x for x in build_handout.validate_evidence(EV, script, SOURCES)))

    def test_handout_text_checks(self):
        good = " ".join(build_handout.REQUIRED_TEXT)
        self.assertEqual(build_handout.check_handout_text(good), [])
        self.assertTrue(build_handout.check_handout_text("0.015 Ω·cm² 是质子电导率"))
        self.assertTrue(build_handout.check_handout_text("2.28×10⁻⁷"))


class ReferenceTests(unittest.TestCase):
    def test_citation_is_built_from_sources_data(self):
        s = copy.deepcopy(SOURCES)
        s[0]["doi"] = "10.9999/test-doi"
        s[0]["title"] = "Changed Title"
        cite = build_references.cite(s[0])
        self.assertIn("10.9999/test-doi", cite)
        self.assertIn("Changed Title", cite)
        self.assertIn("Yan, J.", cite)

    def test_s004_must_stay_unverified(self):
        s = copy.deepcopy(SOURCES)
        next(x for x in s if x["source_id"] == "S-004")["full_text_verified"] = True
        errs = build_references.validate_sources_for_references(s, EV, SCRIPT)
        self.assertTrue(errs)

    def test_release_references_has_no_s004_and_has_dois(self):
        txt = (ROOT / "tools" / "release_REFERENCES.txt").read_text(encoding="utf-8")
        self.assertNotIn("S-004", txt)
        for s in SOURCES:
            if s["source_id"] in ("S-001", "S-002", "S-003"):
                self.assertIn(s["doi"], txt)
                self.assertIn(s["title"], txt)

    def test_l13_nature_split_documented(self):
        md = (ROOT / "docs" / "14-reference-and-evidence-sheet.md").read_text(encoding="utf-8")
        self.assertIn("单电池实验范围", md)
        self.assertIn("作者解释部分", md)
        self.assertIn("边界判断", md)


if __name__ == "__main__":
    unittest.main()
