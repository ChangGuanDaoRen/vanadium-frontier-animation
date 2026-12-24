#!/usr/bin/env python3
"""Unit tests for the M10 human audio review workflow (stdlib unittest only).

Covers:
  - no review results -> all spoke terms stay pending
  - partial review -> verified is rejected; pending is allowed
  - all pass -> apply -> verified + valid audit
  - term issue -> failed_audio_review + REVIEW REQUIRED
  - term uncertain -> stays pending
  - term occurring in several lines requires every occurrence pass
  - audio sha mismatch -> rejected
  - display-only term marked reviewed -> rejected
  - missing human confirmation -> rejected
  - invalid status pair -> rejected
  - malformed results JSON -> rejected
  - verified status without review evidence -> rejected

All fixtures live in tempfile.TemporaryDirectory(); the real data/pronunciation.json is never touched.
Run: python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import audio_review_lib as lib            # noqa: E402
import apply_audio_review as apply_mod    # noqa: E402
import check_audio                        # noqa: E402

NOW = "2026-12-24T12:00:00+08:00"
H1, H2 = "a" * 64, "b" * 64


def make_manifest():
    return {
        "schema_version": "1.0",
        "script_version": "v004",
        "lines": [
            {"line_id": "L01", "audio_file": "dist/audio/lines/L01_48k.wav", "sha256": H1,
             "term_occurrences": [{"term_id": "T-A", "phrase": "alpha", "expected": "e-a1"}]},
            {"line_id": "L02", "audio_file": "dist/audio/lines/L02_48k.wav", "sha256": H2,
             "term_occurrences": [{"term_id": "T-A", "phrase": "alpha2", "expected": "e-a2"},
                                  {"term_id": "T-B", "phrase": "beta", "expected": "e-b"}]},
        ],
        "terms": [
            {"term_id": "T-A", "display_form": "A", "tts_form": "alpha",
             "occurrences": [{"line_id": "L01", "phrase": "alpha", "expected": "e-a1"},
                             {"line_id": "L02", "phrase": "alpha2", "expected": "e-a2"}]},
            {"term_id": "T-B", "display_form": "B", "tts_form": "beta",
             "occurrences": [{"line_id": "L02", "phrase": "beta", "expected": "e-b"}]},
        ],
        "display_only_terms": [{"term_id": "T-D", "display_form": "D", "tts_form": "display-only"}],
    }


def make_pron():
    return [
        {"term_id": "T-A", "display_form": "A", "tts_form": "alpha", "spoken_in_audio": True,
         "tts_verification_status": "pending_audio_test", "audio_review_status": "human_review_required"},
        {"term_id": "T-B", "display_form": "B", "tts_form": "beta", "spoken_in_audio": True,
         "tts_verification_status": "pending_audio_test", "audio_review_status": "human_review_required"},
        {"term_id": "T-D", "display_form": "D", "tts_form": "display-only", "spoken_in_audio": False,
         "tts_verification_status": "not_spoken", "audio_review_status": "not_applicable_display_only"},
    ]


def make_results(line1=("pass", {"T-A": "pass"}), line2=("pass", {"T-A": "pass", "T-B": "pass"}),
                 confirmed=True, reviewed_at=NOW, hashes=None, include_terms=True):
    hashes = hashes or {"L01": H1, "L02": H2}
    def line(lid, verdict, checks):
        return {
            "line_id": lid, "audio_file": f"dist/audio/lines/{lid}_48k.wav", "sha256": hashes[lid],
            "played_to_end": True, "human_confirmed": True, "verdict": verdict,
            "notes": "", "checked_at": NOW if verdict != "pending" else None,
            "term_checks": [{"term_id": tid, "verdict": v, "notes": "",
                             "checked_at": NOW if v != "pending" else None}
                            for tid, v in checks.items()],
        }
    lines = [line("L01", line1[0], line1[1]), line("L02", line2[0], line2[1])]
    payload = {
        "schema_version": "1.0", "script_version": "v004", "reviewed_at": reviewed_at,
        "reviewer": "", "confirmed_human_listened": confirmed, "lines": lines,
    }
    if include_terms:
        payload["terms"] = [
            {"term_id": "T-A", "occurrences": [
                {"line_id": "L01", "phrase": "alpha", "sha256": hashes["L01"], "verdict": line1[1]["T-A"],
                 "notes": "", "checked_at": NOW if line1[1]["T-A"] != "pending" else None},
                {"line_id": "L02", "phrase": "alpha2", "sha256": hashes["L02"], "verdict": line2[1]["T-A"],
                 "notes": "", "checked_at": NOW if line2[1]["T-A"] != "pending" else None},
            ]},
            {"term_id": "T-B", "occurrences": [
                {"line_id": "L02", "phrase": "beta", "sha256": hashes["L02"], "verdict": line2[1]["T-B"],
                 "notes": "", "checked_at": NOW if line2[1]["T-B"] != "pending" else None},
            ]},
        ]
    return payload


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.man = make_manifest()
        self.hashes = {"L01": H1, "L02": H2}

    def audit(self, pron, results):
        return check_audio.audit_review(pron, self.man, results, self.hashes)

    def test_no_results_all_pending(self):
        rev = self.audit(make_pron(), None)
        self.assertEqual(rev["errors"], [])
        self.assertEqual(rev["state"], "PENDING")
        self.assertEqual(rev["counts"]["verified"], 0)
        self.assertEqual(rev["counts"]["pending"], 2)

    def test_partial_review_is_not_complete(self):
        res = make_results(line2=("pending", {"T-A": "pending", "T-B": "pending"}),
                           line1=("pass", {"T-A": "pass"}))
        # line2 pending -> its term checks stay pending
        res["lines"][1]["term_checks"] = [{"term_id": "T-A", "verdict": "pending", "notes": "", "checked_at": None},
                                          {"term_id": "T-B", "verdict": "pending", "notes": "", "checked_at": None}]
        errors, summary = lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=True)
        self.assertTrue(errors)  # not complete
        # partial results alone must not turn anything verified
        rev = self.audit(make_pron(), res)
        self.assertEqual(rev["errors"], [])
        self.assertEqual(rev["counts"]["verified"], 0)

    def test_all_pass_apply_and_verify(self):
        res = make_results()
        errors, summary = lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=True)
        self.assertEqual(errors, [])
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 2)
        changed = apply_mod.apply_plan(pron, plan, res, self.man)
        self.assertEqual(changed, 2)
        rev = self.audit(pron, res)
        self.assertEqual(rev["errors"], [])
        self.assertEqual(rev["state"], "ALL VERIFIED")
        self.assertEqual(rev["counts"]["verified"], 2)
        self.assertEqual(pron[0]["tts_verification_status"], "verified_in_audio")
        self.assertEqual(pron[0]["audio_review_status"], "human_reviewed_pass")
        self.assertEqual(pron[2]["tts_verification_status"], "not_spoken")

    def test_term_issue_marks_failed_and_review_required(self):
        res = make_results(line2=("issue", {"T-A": "pass", "T-B": "issue"}))
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=True)
        self.assertEqual(errors, [])
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 1)   # T-A
        self.assertEqual(counts["issue"], 1)  # T-B
        apply_mod.apply_plan(pron, plan, res, self.man)
        by = {t["term_id"]: t for t in pron}
        self.assertEqual(by["T-A"]["tts_verification_status"], "verified_in_audio")
        self.assertEqual(by["T-B"]["tts_verification_status"], "failed_audio_review")
        self.assertEqual(by["T-B"]["audio_review_status"], "human_reviewed_issue")
        rev = self.audit(pron, res)
        self.assertEqual(rev["state"], "REVIEW REQUIRED")
        self.assertEqual(rev["issue"], ["T-B"])
        self.assertEqual(rev["errors"], [])

    def test_uncertain_stays_pending(self):
        res = make_results(line2=("uncertain", {"T-A": "pass", "T-B": "uncertain"}))
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=True)
        self.assertEqual(errors, [])
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 1)
        self.assertEqual(counts["uncertain"], 1)
        apply_mod.apply_plan(pron, plan, res, self.man)
        by = {t["term_id"]: t for t in pron}
        self.assertEqual(by["T-B"]["tts_verification_status"], "pending_audio_test")
        rev = self.audit(pron, res)
        self.assertEqual(rev["counts"]["verified"], 1)
        self.assertEqual(rev["counts"]["pending"], 1)
        self.assertEqual(rev["state"], "PENDING")

    def test_multi_line_term_needs_every_occurrence(self):
        # T-A: L01 pass, L02 pending -> T-A must stay pending; T-B pass -> verified
        res = make_results(line1=("pass", {"T-A": "pass"}),
                           line2=("pass", {"T-A": "pending", "T-B": "pass"}))
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=False)
        self.assertEqual(errors, [])
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 1)
        self.assertEqual(counts["pending"], 1)
        apply_mod.apply_plan(pron, plan, res, self.man)
        by = {t["term_id"]: t for t in pron}
        self.assertEqual(by["T-A"]["tts_verification_status"], "pending_audio_test")
        self.assertEqual(by["T-B"]["tts_verification_status"], "verified_in_audio")

    def test_sha_mismatch_rejected(self):
        res = make_results(hashes={"L01": "c" * 64, "L02": H2})
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=True)
        self.assertTrue(any("sha256" in e for e in errors), errors)

    def test_stale_manifest_detected(self):
        pron = make_pron()
        rev = check_audio.audit_review(pron, self.man, None, {"L01": "x" * 64, "L02": H2})
        self.assertTrue(any("manifest sha256" in e for e in rev["errors"]))

    def test_display_only_cannot_be_reviewed(self):
        pron = make_pron()
        pron[2]["tts_verification_status"] = "verified_in_audio"
        pron[2]["audio_review_status"] = "human_reviewed_pass"
        rev = self.audit(pron, None)
        self.assertTrue(any("display-only" in e for e in rev["errors"]))
        # results containing the display term are rejected
        res = make_results()
        res["terms"].append({"term_id": "T-D", "occurrences": []})
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes)
        self.assertTrue(any("display-only" in e for e in errors))

    def test_missing_confirmation_rejected(self):
        res = make_results(confirmed=False)
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes)
        self.assertTrue(any("confirmed_human_listened" in e for e in errors))

    def test_invalid_status_pair_rejected(self):
        pron = make_pron()
        pron[0]["tts_verification_status"] = "verified_in_audio"
        pron[0]["audio_review_status"] = "human_review_required"
        rev = self.audit(pron, None)
        self.assertTrue(any("invalid status pair" in e for e in rev["errors"]))

    def test_malformed_results_rejected(self):
        for bad in ([], "x", {"schema_version": "9"}, {"schema_version": "1.0", "lines": "nope"}):
            errors, _ = lib.validate_results(bad, self.man, current_hashes=self.hashes)
            self.assertTrue(errors, f"expected errors for {bad!r}")
        res = make_results(); res["reviewed_at"] = "not-a-time"
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes)
        self.assertTrue(any("reviewed_at" in e for e in errors))

    def test_verified_without_results_is_error(self):
        pron = make_pron()
        pron[0]["tts_verification_status"] = "verified_in_audio"
        pron[0]["audio_review_status"] = "human_reviewed_pass"
        rev = self.audit(pron, None)
        self.assertTrue(any("missing/invalid" in e for e in rev["errors"]), rev["errors"])

    def test_terms_array_disagreement_rejected(self):
        res = make_results()
        res["terms"][0]["occurrences"][0]["verdict"] = "issue"
        errors, _ = lib.validate_results(res, self.man, current_hashes=self.hashes)
        self.assertTrue(any("disagrees" in e for e in errors), errors)

    def test_roundtrip_file_io_in_tempdir(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "manifest.json").write_text(json.dumps(self.man), encoding="utf-8")
            (d / "pron.json").write_text(json.dumps(make_pron(), ensure_ascii=False), encoding="utf-8")
            (d / "results.json").write_text(json.dumps(make_results()), encoding="utf-8")
            # simulate apply via library using file paths
            man = lib.load_json(d / "manifest.json"); pron = lib.load_json(d / "pron.json")
            res = lib.load_json(d / "results.json")
            errs, _ = lib.validate_results(res, man, current_hashes=self.hashes, require_complete=True)
            self.assertEqual(errs, [])
            plan, counts = apply_mod.plan_updates(pron, man, res)
            apply_mod.apply_plan(pron, plan, res, man)
            (d / "pron.json").write_text(json.dumps(pron, ensure_ascii=False, indent=2), encoding="utf-8")
            rev = check_audio.audit_review(lib.load_json(d / "pron.json"), man, res, self.hashes)
            self.assertEqual(rev["state"], "ALL VERIFIED")
            self.assertEqual(rev["errors"], [])


if __name__ == "__main__":
    unittest.main()
