#!/usr/bin/env python3
"""Unit tests for the M11 human audio review state machine (stdlib unittest only).

All fixtures live in memory / tempfile.TemporaryDirectory(); the real data/pronunciation.json and
reports/audio-review-results.json are never touched.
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
        "schema_version": "1.0", "script_version": "v004",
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


def _line(lid, verdict, checks, hashes, played=True, confirmed=True, ts=NOW):
    return {
        "line_id": lid, "audio_file": f"dist/audio/lines/{lid}_48k.wav", "sha256": hashes[lid],
        "played_to_end": played, "human_confirmed": confirmed, "verdict": verdict,
        "notes": "", "checked_at": ts if verdict != "pending" else None,
        "term_checks": [{"term_id": tid, "verdict": v, "notes": "", "checked_at": ts if v != "pending" else None}
                        for tid, v in checks.items()],
    }


def make_results(line1=("pass", {"T-A": "pass"}, {}), line2=("pass", {"T-A": "pass", "T-B": "pass"}, {}),
                 confirmed=True, reviewed_at=NOW, hashes=None, include_terms=True, ts=NOW):
    hashes = hashes or {"L01": H1, "L02": H2}
    l1 = _line("L01", line1[0], line1[1], hashes, ts=ts, **line1[2])
    l2 = _line("L02", line2[0], line2[1], hashes, ts=ts, **line2[2])
    payload = {"schema_version": "1.0", "script_version": "v004", "reviewed_at": reviewed_at,
               "reviewer": "", "confirmed_human_listened": confirmed, "lines": [l1, l2]}
    if include_terms:
        payload["terms"] = [
            {"term_id": "T-A", "occurrences": [
                {"line_id": "L01", "phrase": "alpha", "sha256": hashes["L01"], "verdict": line1[1]["T-A"], "notes": "",
                 "checked_at": ts if line1[1]["T-A"] != "pending" else None},
                {"line_id": "L02", "phrase": "alpha2", "sha256": hashes["L02"], "verdict": line2[1]["T-A"], "notes": "",
                 "checked_at": ts if line2[1]["T-A"] != "pending" else None}]},
            {"term_id": "T-B", "occurrences": [
                {"line_id": "L02", "phrase": "beta", "sha256": hashes["L02"], "verdict": line2[1]["T-B"], "notes": "",
                 "checked_at": ts if line2[1]["T-B"] != "pending" else None}]},
        ]
    return payload


class ReviewStateMachineTests(unittest.TestCase):
    def setUp(self):
        self.man = make_manifest()
        self.hashes = {"L01": H1, "L02": H2}

    def validate(self, res, complete=False):
        return lib.validate_results(res, self.man, current_hashes=self.hashes, require_complete=complete)

    def audit(self, pron, res):
        return check_audio.audit_review(pron, self.man, res, self.hashes)

    # ---------- A. partial progress ----------
    def test_partial_progress_can_be_saved_without_global_confirmation(self):
        res = make_results(confirmed=False, line1=("pass", {"T-A": "pass"}, {}),
                           line2=("pending", {"T-A": "pending", "T-B": "pending"}, {}))
        res["lines"][1]["checked_at"] = None
        res["lines"][1]["human_confirmed"] = False
        res["lines"][1]["played_to_end"] = False
        errors, summary = self.validate(res, complete=False)
        self.assertEqual(errors, [])
        self.assertFalse(summary["all_reviewed"])
        self.assertEqual(lib.overall_state(summary), "DRAFT")
        # partial results must not turn any term into verified
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 0)
        rev = self.audit(pron, res)
        self.assertEqual(rev["counts"]["verified"], 0)
        self.assertEqual(rev["state"], "DRAFT")

    def test_partial_progress_cannot_be_applied(self):
        res = make_results(confirmed=False, line2=("pending", {"T-A": "pending", "T-B": "pending"}, {}))
        errors, _ = self.validate(res, complete=True)
        self.assertTrue(any("complete" in e or "missing" in e for e in errors), errors)

    def test_non_pending_line_requires_confirmation_and_playback_and_timestamp(self):
        for patch in ({"human_confirmed": False}, {"played_to_end": False}, {"checked_at": "2026-12-24T12:00:00"}):
            res = make_results(confirmed=False)
            res["lines"][0].update(patch)
            errors, _ = self.validate(res)
            self.assertTrue(errors, f"expected error for {patch}")
            self.assertTrue(any("L01" in e for e in errors), errors)

    def test_timestamp_requires_timezone(self):
        res = make_results(ts="2026-12-24T12:00:00")  # no timezone
        errors, _ = self.validate(res)
        self.assertTrue(any("timezone" in e for e in errors), errors)

    # ---------- B. complete submission ----------
    def test_complete_all_pass_apply_and_audit(self):
        res = make_results()
        errors, summary = self.validate(res, complete=True)
        self.assertEqual(errors, [])
        self.assertTrue(summary["all_reviewed"])
        self.assertTrue(summary["all_pass"])
        self.assertEqual(lib.overall_state(summary), "ALL_PASS")
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 2)
        apply_mod.apply_plan(pron, plan, res, self.man)
        rev = self.audit(pron, res)
        self.assertEqual(rev["errors"], [])
        self.assertEqual(rev["state"], "ALL_PASS")
        self.assertEqual(rev["line_state"], "ALL_PASS")
        self.assertEqual(rev["term_state"], "ALL_PASS")
        self.assertEqual(rev["counts"]["verified"], 2)

    def test_confirmed_true_requires_all_items_reviewed(self):
        res = make_results(confirmed=True, line2=("pass", {"T-A": "pass", "T-B": "pending"}, {}))
        res["terms"][1]["occurrences"][0]["verdict"] = "pending"
        res["terms"][1]["occurrences"][0]["checked_at"] = None
        res["lines"][1]["term_checks"][1]["verdict"] = "pending"
        res["lines"][1]["term_checks"][1]["checked_at"] = None
        errors, summary = self.validate(res)
        self.assertTrue(errors)
        self.assertFalse(summary["all_reviewed"])
        self.assertEqual(lib.overall_state(summary), "DRAFT")

    def test_multi_line_term_needs_every_occurrence(self):
        # T-A appears in L01 and L02; only L01 judged -> T-A must stay pending, T-B (L02) passes
        res = make_results(confirmed=False, line1=("pass", {"T-A": "pass"}, {}),
                           line2=("pass", {"T-A": "pending", "T-B": "pass"}, {}))
        res["terms"][0]["occurrences"][1]["verdict"] = "pending"
        res["terms"][0]["occurrences"][1]["checked_at"] = None
        res["lines"][1]["term_checks"][0]["verdict"] = "pending"
        res["lines"][1]["term_checks"][0]["checked_at"] = None
        errors, summary = self.validate(res, complete=False)
        self.assertEqual(errors, [])
        self.assertFalse(summary["all_reviewed"])
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["pass"], 1)
        self.assertEqual(counts["pending"], 1)
        apply_mod.apply_plan(pron, plan, res, self.man)
        by = {t["term_id"]: t for t in pron}
        self.assertEqual(by["T-A"]["tts_verification_status"], "pending_audio_test")
        self.assertEqual(by["T-B"]["tts_verification_status"], "verified_in_audio")

    # ---------- C. issue / uncertain, two dimensions ----------

    def test_line_audio_issue_blocks_all_pass_even_if_terms_pass(self):
        res = make_results(confirmed=True, line1=("issue", {"T-A": "pass"}, {}))
        errors, summary = self.validate(res, complete=True)
        self.assertEqual(errors, [])
        self.assertTrue(summary["has_issue"])
        self.assertFalse(summary["all_pass"])
        self.assertEqual(lib.overall_state(summary), "REVIEW_REQUIRED")
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        apply_mod.apply_plan(pron, plan, res, self.man)
        rev = self.audit(pron, res)
        self.assertEqual(rev["line_state"], "REVIEW_REQUIRED")
        self.assertEqual(rev["term_state"], "ALL_PASS")  # terms all pass...
        self.assertEqual(rev["state"], "REVIEW_REQUIRED")  # ...but overall is REVIEW REQUIRED
        self.assertFalse(rev["errors"])

    def test_term_issue_marks_failed_and_review_required(self):
        res = make_results(confirmed=True, line2=("pass", {"T-A": "pass", "T-B": "issue"}, {}))
        errors, _ = self.validate(res, complete=True)
        self.assertEqual(errors, [])
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["issue"], 1)
        apply_mod.apply_plan(pron, plan, res, self.man)
        by = {t["term_id"]: t for t in pron}
        self.assertEqual(by["T-A"]["tts_verification_status"], "verified_in_audio")
        self.assertEqual(by["T-B"]["tts_verification_status"], "failed_audio_review")
        rev = self.audit(pron, res)
        self.assertEqual(rev["state"], "REVIEW_REQUIRED")
        self.assertEqual(rev["issue"], ["T-B"])

    def test_issue_in_results_reported_even_before_apply(self):
        res = make_results(confirmed=True, line2=("pass", {"T-A": "pass", "T-B": "issue"}, {}))
        rev = self.audit(make_pron(), res)  # pronunciation.json still all pending
        self.assertEqual(rev["state"], "REVIEW_REQUIRED")
        self.assertTrue(rev["results_has_issue"])
        self.assertTrue(any("not yet synchronized" in n for n in rev["notes"]), rev["notes"])
        self.assertEqual(rev["counts"]["verified"], 0)

    def test_uncertain_stays_pending(self):
        res = make_results(confirmed=True, line2=("pass", {"T-A": "pass", "T-B": "uncertain"}, {}))
        errors, summary = self.validate(res, complete=True)
        self.assertEqual(errors, [])
        self.assertTrue(summary["all_reviewed"])
        self.assertTrue(summary["has_uncertain"])
        self.assertFalse(summary["all_pass"])
        self.assertEqual(lib.overall_state(summary), "READY_TO_APPLY")
        pron = make_pron()
        plan, counts = apply_mod.plan_updates(pron, self.man, res)
        self.assertEqual(counts["uncertain"], 1)
        apply_mod.apply_plan(pron, plan, res, self.man)
        by = {t["term_id"]: t for t in pron}
        self.assertEqual(by["T-B"]["tts_verification_status"], "pending_audio_test")
        rev = self.audit(pron, res)
        self.assertEqual(rev["state"], "READY_TO_APPLY")
        self.assertEqual(rev["counts"]["verified"], 1)

    def test_failed_evidence_must_match_results(self):
        res = make_results(confirmed=True, line2=("pass", {"T-A": "pass", "T-B": "issue"}, {}))
        pron = make_pron()
        plan, _ = apply_mod.plan_updates(pron, self.man, res)
        apply_mod.apply_plan(pron, plan, res, self.man)
        # tamper evidence: wrong phrase hash or missing occurrence
        bad = json.loads(json.dumps(pron))
        tb = next(t for t in bad if t["term_id"] == "T-B")
        tb["audio_review"]["occurrences"][0]["sha256"] = "c" * 64
        rev = self.audit(bad, res)
        self.assertTrue(any("failed_audio_review" in e for e in rev["errors"]), rev["errors"])
        bad2 = json.loads(json.dumps(pron))
        tb2 = next(t for t in bad2 if t["term_id"] == "T-B")
        tb2["audio_review"]["occurrences"] = []
        rev2 = self.audit(bad2, res)
        self.assertTrue(any("failed_audio_review" in e for e in rev2["errors"]), rev2["errors"])

    def test_verified_without_results_is_error(self):
        pron = make_pron()
        pron[0]["tts_verification_status"] = "verified_in_audio"
        pron[0]["audio_review_status"] = "human_reviewed_pass"
        rev = self.audit(pron, None)
        self.assertTrue(any("missing/incomplete" in e for e in rev["errors"]), rev["errors"])

    def test_sha_mismatch_rejected(self):
        res = make_results(hashes={"L01": "c" * 64, "L02": H2})
        errors, _ = self.validate(res, complete=True)
        self.assertTrue(any("sha256" in e for e in errors), errors)
        rev = self.audit(make_pron(), res)
        self.assertEqual(rev["state"], "REVIEW_REQUIRED")
        self.assertTrue(rev["stale_audio"])

    def test_stale_manifest_detected(self):
        rev = check_audio.audit_review(make_pron(), self.man, None, {"L01": "x" * 64, "L02": H2})
        self.assertTrue(any("manifest sha256" in e for e in rev["errors"]))

    def test_display_only_cannot_be_reviewed(self):
        pron = make_pron()
        pron[2]["tts_verification_status"] = "verified_in_audio"
        pron[2]["audio_review_status"] = "human_reviewed_pass"
        rev = self.audit(pron, None)
        self.assertTrue(any("display-only" in e for e in rev["errors"]))
        res = make_results()
        res["terms"].append({"term_id": "T-D", "occurrences": []})
        errors, _ = self.validate(res)
        self.assertTrue(any("display-only" in e for e in errors))

    def test_missing_confirmation_rejected_for_full(self):
        res = make_results(confirmed=False)
        errors, _ = self.validate(res, complete=True)
        self.assertTrue(any("confirmed_human_listened" in e for e in errors), errors)

    def test_invalid_status_pair_rejected(self):
        pron = make_pron()
        pron[0]["tts_verification_status"] = "verified_in_audio"
        pron[0]["audio_review_status"] = "human_review_required"
        rev = self.audit(pron, None)
        self.assertTrue(any("invalid status pair" in e for e in rev["errors"]))

    def test_malformed_results_rejected(self):
        for bad in ([], "x", {"schema_version": "9"}, {"schema_version": "1.0", "lines": "nope"}):
            errors, _ = self.validate(bad)
            self.assertTrue(errors, f"expected errors for {bad!r}")
        res = make_results()
        res["reviewed_at"] = "not-a-time"
        errors, _ = self.validate(res)
        self.assertTrue(any("reviewed_at" in e for e in errors), errors)

    def test_duplicate_and_missing_occurrences_rejected(self):
        res = make_results()
        res["terms"][0]["occurrences"].append(dict(res["terms"][0]["occurrences"][0]))
        errors, _ = self.validate(res)
        self.assertTrue(any("duplicate occurrence" in e for e in errors), errors)
        res2 = make_results()
        res2["terms"][0]["occurrences"].pop()
        errors2, _ = self.validate(res2)
        self.assertTrue(any("missing occurrence" in e for e in errors2), errors2)

    def test_terms_array_disagreement_rejected(self):
        res = make_results()
        res["terms"][0]["occurrences"][0]["verdict"] = "issue"
        errors, _ = self.validate(res)
        self.assertTrue(any("disagrees" in e for e in errors), errors)

    def test_occurrence_judged_on_pending_line_rejected(self):
        res = make_results(confirmed=False, line2=("pending", {"T-A": "pass", "T-B": "pending"}, {}))
        errors, _ = self.validate(res)
        self.assertTrue(any("L02/T-A" in e for e in errors), errors)

    def test_apply_refuses_when_manifest_hash_stale(self):
        # simulate stale manifest: pron verified while results hash != current
        res = make_results(confirmed=True)
        pron = make_pron()
        plan, _ = apply_mod.plan_updates(pron, self.man, res)
        apply_mod.apply_plan(pron, plan, res, self.man)
        # current hash changed -> validate of results against current fails
        errors, _ = lib.validate_results(res, self.man, current_hashes={"L01": "z" * 64, "L02": H2})
        self.assertTrue(errors)
        rev = check_audio.audit_review(pron, self.man, res, {"L01": "z" * 64, "L02": H2})
        self.assertTrue(rev["errors"] or rev["state"] == "REVIEW_REQUIRED")

    def test_all_items_judged_but_not_complete_submission_is_draft(self):
        # all 13-ish lines judged pass, but confirmed_human_listened stays false -> DRAFT, never ALL_PASS
        res = make_results(confirmed=False)
        errors, summary = self.validate(res, complete=False)
        self.assertEqual(errors, [])
        self.assertTrue(summary["all_reviewed"])
        self.assertTrue(summary["all_pass"])
        self.assertFalse(summary["global_confirmed"])
        self.assertEqual(lib.overall_state(summary), "DRAFT")
        pron = make_pron()
        plan, _ = apply_mod.plan_updates(pron, self.man, res)
        apply_mod.apply_plan(pron, plan, res, self.man)
        rev = self.audit(pron, res)
        self.assertEqual(rev["state"], "DRAFT")

    def test_line_uncertain_with_all_terms_pass_is_ready_to_apply_not_all_pass(self):
        res = make_results(confirmed=True, line1=("uncertain", {"T-A": "pass"}, {}),
                           line2=("pass", {"T-A": "pass", "T-B": "pass"}, {}))
        errors, summary = self.validate(res, complete=True)
        self.assertEqual(errors, [])
        self.assertTrue(summary["all_reviewed"])
        self.assertTrue(summary["has_uncertain"])
        self.assertFalse(summary["all_pass"])
        self.assertEqual(lib.overall_state(summary), "READY_TO_APPLY")
        pron = make_pron()
        plan, _ = apply_mod.plan_updates(pron, self.man, res)
        apply_mod.apply_plan(pron, plan, res, self.man)
        rev = self.audit(pron, res)
        self.assertEqual(rev["line_state"], "READY_TO_APPLY")
        self.assertEqual(rev["state"], "READY_TO_APPLY")
        self.assertNotEqual(rev["state"], "ALL_PASS")

    def test_complete_all_pass_unapplied_reports_all_pass_with_warning(self):
        res = make_results(confirmed=True)
        rev = self.audit(make_pron(), res)
        self.assertEqual(rev["state"], "ALL_PASS")
        self.assertTrue(any("apply_audio_review" in w for w in rev["warnings"]), rev["warnings"])

    def test_partial_never_all_pass_backend(self):
        res = make_results(confirmed=False, line1=("pass", {"T-A": "pass"}, {}))
        errors, summary = self.validate(res, complete=False)
        self.assertEqual(errors, [])
        self.assertEqual(lib.overall_state(summary), "DRAFT")

    def test_roundtrip_file_io_in_tempdir(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "manifest.json").write_text(json.dumps(self.man), encoding="utf-8")
            (d / "pron.json").write_text(json.dumps(make_pron(), ensure_ascii=False), encoding="utf-8")
            (d / "results.json").write_text(json.dumps(make_results()), encoding="utf-8")
            man = lib.load_json(d / "manifest.json"); pron = lib.load_json(d / "pron.json")
            res = lib.load_json(d / "results.json")
            errs, _ = lib.validate_results(res, man, current_hashes=self.hashes, require_complete=True)
            self.assertEqual(errs, [])
            plan, counts = apply_mod.plan_updates(pron, man, res)
            apply_mod.apply_plan(pron, plan, res, man)
            apply_mod.atomic_write_json(d / "pron.json", pron)
            rev = check_audio.audit_review(lib.load_json(d / "pron.json"), man, res, self.hashes)
            self.assertEqual(rev["state"], "ALL_PASS")
            self.assertEqual(rev["errors"], [])


if __name__ == "__main__":
    unittest.main()
