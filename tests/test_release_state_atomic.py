#!/usr/bin/env python3
"""M12.7 release state derivation + atomic release.json write tests.

All synthetic state lives in TemporaryDirectory; real data/pronunciation.json,
reports/audio-review-results.json and data/release.json are never modified.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import release_state  # noqa: E402
import audio_review_lib as lib  # noqa: E402

VERSION = "v9.9.0"
TS = "2026-12-24T12:00:00+08:00"
NOW_TS = "2026-12-24T12:00:00+08:00"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_repo(base: Path, *, chars=6, speech=2.0, pron_status=("pending_audio_test", "human_review_required")):
    def put(rel, obj):
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(obj, (bytes, bytearray)):
            p.write_bytes(bytes(obj))
        elif isinstance(obj, str):
            p.write_text(obj, encoding="utf-8")
        else:
            p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

    rel = {
        "release_version": VERSION, "release_date": "2026-12-24",
        "zip_name": f"vanadium-frontier-animation-{VERSION}.zip",
        "zip_path": f"dist/release/vanadium-frontier-animation-{VERSION}.zip",
        "zip_root": f"vanadium-frontier-animation-{VERSION}",
        "release_status": "COMPLETE_WITH_WARNINGS", "audio_review_status": "PENDING", "warnings": [],
        "previous_releases": [], "classroom_hardware_test_status": "PENDING",
        "media_container_metadata_changed": True, "encoded_streams_changed": False,
    }
    put("data/release.json", rel)
    put("dist/release/" + rel["zip_name"], b"dummy zip bytes")
    put("data/script.json", {"script_version": "vtest", "lines": [{"line_id": "L01", "tts_text": "一" * chars, "char_count": chars}]})
    put("data/timeline.json", {"script_version": "vtest", "total_sec": speech + 0.8, "video_sec": speech + 0.8,
                               "total_frames": 30, "lines": [{"line_id": "L01", "duration_sec": speech, "gap_after_sec": 0.0}]})
    put("data/pacing.json", {"pacing_version": "p0", "script_version": "vtest", "head_sec": 0.0, "tail_sec": 0.0})
    wav = b"RIFFfakewav" + b"\x00" * 32
    put("dist/audio/lines/L01_48k.wav", wav)
    h = sha(wav)
    manifest = {
        "schema_version": "1.0", "script_version": "vtest",
        "lines": [{"line_id": "L01", "audio_file": "dist/audio/lines/L01_48k.wav", "sha256": h,
                   "term_occurrences": [{"term_id": "T-001", "phrase": "term-one", "expected": "x"}]}],
        "terms": [{"term_id": "T-001", "display_form": "T1", "tts_form": "term-one", "pronunciation": "x",
                   "occurrences": [{"line_id": "L01", "phrase": "term-one", "expected": "x"}]}],
        "display_only_terms": [],
    }
    put("data/audio-review-manifest.json", manifest)
    pron = [{"term_id": "T-001", "display_form": "T1", "tts_form": "term-one", "spoken_in_audio": True,
             "tts_verification_status": pron_status[0], "audio_review_status": pron_status[1]}]
    if pron_status[0] == "verified_in_audio":
        pron[0]["audio_review"] = {"result": "pass", "reviewed_at": TS, "occurrences": [
            {"line_id": "L01", "phrase": "term-one", "sha256": h, "verdict": "pass"}]}
    if pron_status[0] == "failed_audio_review":
        pron[0]["audio_review"] = {"result": "issue", "reviewed_at": TS, "occurrences": [
            {"line_id": "L01", "phrase": "term-one", "sha256": h, "verdict": "issue"}]}
    put("data/pronunciation.json", pron)
    return {"manifest": manifest, "hash": h}


def make_results(manifest, *, line_verdict="pass", term_verdict="pass", confirmed=True, sha_override=None):
    h = sha_override or manifest["lines"][0]["sha256"]
    l = manifest["lines"][0]
    return {
        "schema_version": "1.0", "script_version": manifest["script_version"],
        "reviewed_at": NOW_TS, "reviewer": "", "confirmed_human_listened": confirmed,
        "lines": [{"line_id": "L01", "audio_file": l["audio_file"], "sha256": h,
                   "played_to_end": True, "human_confirmed": True, "verdict": line_verdict, "notes": "",
                   "checked_at": NOW_TS if line_verdict != "pending" else None,
                   "term_checks": [{"term_id": "T-001", "verdict": term_verdict, "notes": "",
                                    "checked_at": NOW_TS if term_verdict != "pending" else None}]}],
        "terms": [{"term_id": "T-001", "occurrences": [
            {"line_id": "L01", "phrase": "term-one", "sha256": h, "verdict": term_verdict, "notes": "",
             "checked_at": NOW_TS if term_verdict != "pending" else None}]}],
    }


def put_results(repo: Path, results):
    p = repo / "reports" / "audio-review-results.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")


def derive(repo: Path, color_ok=True, classroom_record=None, release_patch=None):
    if release_patch:
        p = repo / "data" / "release.json"
        rel = json.loads(p.read_text(encoding="utf-8"))
        rel.update(release_patch)
        p.write_text(json.dumps(rel, ensure_ascii=False), encoding="utf-8")
    with mock.patch.object(release_state, "mp4_color", return_value={"present": True, "ok": color_ok,
                                                                      "color_range": "tv" if color_ok else "unknown",
                                                                      "color_space": "bt709", "color_primaries": "bt709", "color_transfer": "bt709"}):
        return release_state.derive(repo)


class ReleaseStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        self.info = make_repo(self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_results_is_draft_pending(self):
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "DRAFT")
        self.assertEqual(d["derived_audio_review_status"], "PENDING")
        self.assertEqual(d["derived_release_status"], "COMPLETE_WITH_WARNINGS")
        self.assertTrue(any(w.startswith("W2:") for w in d["warnings"]))
        self.assertTrue(any(w.startswith("W7:") for w in d["warnings"]))
        self.assertFalse(any(w.startswith("W6:") for w in d["warnings"]))
        self.assertFalse(any(w.startswith("W1:") for w in d["warnings"]))
        self.assertEqual(d["problems"], [])

    def test_partial_results_is_draft_pending(self):
        res = make_results(self.info["manifest"], line_verdict="pending", term_verdict="pending", confirmed=False)
        put_results(self.repo, res)
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "DRAFT")
        self.assertEqual(d["derived_audio_review_status"], "PENDING")

    def test_all_pass_verified_is_all_verified_and_complete_without_warnings(self):
        put_results(self.repo, make_results(self.info["manifest"]))
        d = derive(self.repo, release_patch={"classroom_hardware_test_status": "passed"})
        self.assertEqual(d["audio_overall"], "ALL_PASS")
        # verified_in_audio in pron is required for ALL_VERIFIED
        self.assertEqual(d["derived_audio_review_status"], "PENDING")
        self.assertEqual([w[:3] for w in d["warnings"]], ["W2:", "W7:"])
        # now write pron verified + classroom record to also clear W7
        self.info = make_repo(self.repo, pron_status=("verified_in_audio", "human_reviewed_pass"))
        rec = self.repo / "reports" / "classroom-hardware-test.md"
        rec.parent.mkdir(parents=True, exist_ok=True)
        rec.write_text("record\n", encoding="utf-8")
        d2 = derive(self.repo, release_patch={"classroom_hardware_test_status": "passed",
                                              "classroom_hardware_test_record": "reports/classroom-hardware-test.md"})
        self.assertEqual(d2["audio_overall"], "ALL_PASS")
        self.assertEqual(d2["derived_audio_review_status"], "ALL_VERIFIED")
        self.assertEqual(d2["warnings"], [])
        self.assertEqual(d2["derived_release_status"], "COMPLETE")

    def test_uncertain_is_not_verified(self):
        put_results(self.repo, make_results(self.info["manifest"], line_verdict="uncertain"))
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "READY_TO_APPLY")
        self.assertEqual(d["derived_audio_review_status"], "PENDING")
        self.assertTrue(any("UNCERTAIN" in w for w in d["warnings"]))

    def test_term_uncertain_is_not_verified(self):
        put_results(self.repo, make_results(self.info["manifest"], term_verdict="uncertain"))
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "READY_TO_APPLY")
        self.assertEqual(d["derived_audio_review_status"], "PENDING")

    def test_line_issue_is_review_required(self):
        put_results(self.repo, make_results(self.info["manifest"], line_verdict="issue"))
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "REVIEW_REQUIRED")
        self.assertEqual(d["derived_audio_review_status"], "REVIEW_REQUIRED")
        self.assertEqual(d["derived_release_status"], "REVIEW_REQUIRED")

    def test_term_issue_is_review_required(self):
        self.info = make_repo(self.repo, pron_status=("failed_audio_review", "human_reviewed_issue"))
        put_results(self.repo, make_results(self.info["manifest"], term_verdict="issue"))
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "REVIEW_REQUIRED")
        self.assertEqual(d["derived_release_status"], "REVIEW_REQUIRED")

    def test_stale_audio_hash_is_review_required(self):
        put_results(self.repo, make_results(self.info["manifest"], sha_override="0" * 64))
        d = derive(self.repo)
        self.assertEqual(d["audio_overall"], "REVIEW_REQUIRED")
        self.assertTrue(d["review"]["stale_audio"])

    def test_color_metadata_warning_toggles(self):
        d_bad = derive(self.repo, color_ok=False)
        self.assertTrue(any(w.startswith("W6:") for w in d_bad["warnings"]))
        d_ok = derive(self.repo, color_ok=True)
        self.assertFalse(any(w.startswith("W6:") for w in d_ok["warnings"]))

    def test_fast_speech_produces_w1(self):
        tmp2 = Path(self.tmp.name) / "fast"
        make_repo(tmp2, chars=20, speech=2.0)  # 10 chars/s > 4.5
        d = derive(tmp2)
        self.assertTrue(any(w.startswith("W1:") for w in d["warnings"]))

    def test_classroom_pending_has_w7_and_passed_clears_only_with_record(self):
        d = derive(self.repo)
        self.assertTrue(any(w.startswith("W7:") for w in d["warnings"]))
        d2 = derive(self.repo, release_patch={"classroom_hardware_test_status": "passed"})
        self.assertTrue(any(w.startswith("W7:") for w in d2["warnings"]), "passed without record must not clear W7")

    def test_previous_release_hash_protection(self):
        prev = self.repo / "dist/release/vanadium-frontier-animation-v1.0.1.zip"
        prev.write_bytes(b"old")
        rel = json.loads((self.repo / "data/release.json").read_text(encoding="utf-8"))
        rel["previous_releases"] = [{"release_version": "v1.0.1", "zip_path": "dist/release/vanadium-frontier-animation-v1.0.1.zip",
                                     "zip_sha256": sha(b"old")}]
        (self.repo / "data/release.json").write_text(json.dumps(rel), encoding="utf-8")
        self.assertEqual(derive(self.repo)["problems"], [])
        prev.write_bytes(b"tampered")
        self.assertTrue(any("hash changed" in p for p in derive(self.repo)["problems"]))


class AtomicWriteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        make_repo(self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def test_write_release_json_atomic_success(self):
        p = self.repo / "data" / "release.json"
        rel = json.loads(p.read_text(encoding="utf-8"))
        rel["warnings"] = ["W9: test"]
        release_state.write_release_json(p, rel)
        self.assertEqual(json.loads(p.read_text(encoding="utf-8"))["warnings"], ["W9: test"])
        leftovers = [x.name for x in p.parent.iterdir() if x.name.startswith(".") and x.name.endswith(".tmp")]
        self.assertEqual(leftovers, [])

    def test_write_release_json_rejects_missing_keys_and_keeps_file(self):
        p = self.repo / "data" / "release.json"
        before = p.read_bytes()
        with self.assertRaises(ValueError):
            release_state.write_release_json(p, {"release_version": VERSION})
        self.assertEqual(p.read_bytes(), before)

    def test_write_release_json_rejects_non_json_and_keeps_file(self):
        p = self.repo / "data" / "release.json"
        before = p.read_bytes()
        bad = json.loads(before.decode("utf-8"))
        bad["warnings"] = [123]
        with self.assertRaises(ValueError):
            release_state.write_release_json(p, bad)
        self.assertEqual(p.read_bytes(), before)

    def test_main_apply_updates_file_and_refuses_on_problems(self):
        p = self.repo / "data" / "release.json"
        before = json.loads(p.read_text(encoding="utf-8"))
        buf = io.StringIO()
        with mock.patch.object(release_state, "ROOT", self.repo), \
                mock.patch.object(release_state, "mp4_color", return_value={"present": True, "ok": True}), \
                mock.patch.object(sys, "argv", ["release_state.py", "--apply"]), \
                contextlib.redirect_stdout(buf):
            code = release_state.main()
        self.assertEqual(code, 0, buf.getvalue())
        after = json.loads(p.read_text(encoding="utf-8"))
        self.assertTrue(any(w.startswith("W2:") for w in after["warnings"]))
        self.assertEqual(after["audio_review_status"], "PENDING")
        self.assertNotEqual(after["warnings"], before["warnings"])

        # break a structural prerequisite: previous release zip missing -> problems -> refuse write
        (self.repo / "dist/release" / after["zip_name"]).unlink()
        snap = p.read_bytes()
        buf2 = io.StringIO()
        with mock.patch.object(release_state, "ROOT", self.repo), \
                mock.patch.object(release_state, "mp4_color", return_value={"present": True, "ok": True}), \
                mock.patch.object(sys, "argv", ["release_state.py", "--apply"]), \
                contextlib.redirect_stdout(buf2):
            code2 = release_state.main()
        self.assertEqual(code2, 1)
        self.assertIn("NOT WRITTEN", buf2.getvalue())
        self.assertEqual(p.read_bytes(), snap)

    def test_real_repo_state_is_consistent(self):
        d = release_state.derive(ROOT)
        rel = json.loads((ROOT / "data" / "release.json").read_text(encoding="utf-8"))
        self.assertEqual(d["problems"], [])
        self.assertEqual(d["derived_release_status"], rel["release_status"])
        self.assertEqual(d["derived_audio_review_status"], rel["audio_review_status"])
        self.assertEqual(d["audio_overall"], "DRAFT")
        self.assertTrue(any(w.startswith("W1:") for w in d["warnings"]))
        self.assertTrue(any(w.startswith("W2:") for w in d["warnings"]))
        self.assertTrue(any(w.startswith("W7:") for w in d["warnings"]))
        self.assertFalse(any(w.startswith("W6:") for w in d["warnings"]))


if __name__ == "__main__":
    unittest.main()
