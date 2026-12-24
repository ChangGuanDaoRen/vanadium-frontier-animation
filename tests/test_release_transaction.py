#!/usr/bin/env python3
"""M12.3 transactional packaging tests (tools/package_release.py + tools/release_zip.py).

All builds happen in a synthetic repo under TemporaryDirectory (package_release.ROOT is patched);
the real v1.0.2 ZIP and real release files are never touched.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import package_release  # noqa: E402
import release_zip as rz  # noqa: E402

VERSION = "v9.9.0"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make_repo(base: Path, version: str = VERSION, pending: bool = True) -> Path:
    def put(rel: str, text: str | bytes):
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, str):
            p.write_text(text, encoding="utf-8")
        else:
            p.write_bytes(text)

    release = {
        "release_version": version, "release_date": "2026-12-24",
        "zip_name": f"vanadium-frontier-animation-{version}.zip",
        "zip_path": f"dist/release/vanadium-frontier-animation-{version}.zip",
        "zip_root": f"vanadium-frontier-animation-{version}",
        "primary_video": "dist/vanadium-frontier-animation.mp4",
        "subtitle": "dist/vanadium-frontier-animation.srt",
        "primary_html": "index.html",
        "references_txt": "tools/release_REFERENCES.txt",
        "handout_pdf": "dist/handout/classroom-handout.pdf",
        "audio_master": "dist/audio/vanadium_voiceover_48k_mono.wav",
        "media_container_metadata_changed": True, "encoded_streams_changed": False,
    }
    put("data/release.json", json.dumps(release, ensure_ascii=False, indent=2))
    put("data/script.json", json.dumps({"script_version": "vtest", "lines": [
        {"line_id": "L01", "tts_text": "一二三四五六", "char_count": 6}]}, ensure_ascii=False))
    put("data/timeline.json", json.dumps({"script_version": "vtest", "total_sec": 2.0, "video_sec": 2.0,
                                          "total_frames": 60, "lines": [
                                              {"line_id": "L01", "duration_sec": 2.0, "gap_after_sec": 0.0}]}))
    put("data/pacing.json", json.dumps({"pacing_version": "p0", "script_version": "vtest",
                                        "head_sec": 0.0, "tail_sec": 0.0, "gaps": []}))
    put("data/pronunciation.json", json.dumps([{
        "term_id": "T-001", "spoken_in_audio": True,
        "tts_verification_status": "pending_audio_test" if pending else "verified_in_audio",
        "audio_review_status": "human_review_required" if pending else "human_reviewed_pass",
    }], ensure_ascii=False))
    put("data/sources.json", json.dumps([
        {"source_id": "S-001", "doi": "10.1000/test.001", "title": "Test Title One", "full_text_verified": True},
        {"source_id": "S-004", "doi": "10.1000/test.004", "title": "Unverified Four", "full_text_verified": False},
    ], ensure_ascii=False))
    put("tools/release_readme.txt", f"fake release {version}\n")
    put("tools/release_REFERENCES.txt", "S-001 DOI 10.1000/test.001 Test Title One\n")
    put("dist/vanadium-frontier-animation.mp4", b"fake mp4 bytes " * 20)
    put("dist/vanadium-frontier-animation.srt", "1\n00:00:00,000 --> 00:00:02,000\n字幕\n")
    put("index.html", "<!doctype html><title>test</title>")
    put("dist/handout/classroom-handout.pdf", b"%PDF-1.4 fake\n")
    put("dist/audio/vanadium_voiceover_48k_mono.wav", b"RIFFfakewavdata")
    return base


def run_main(repo: Path, argv: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with mock.patch.object(package_release, "ROOT", repo), \
            mock.patch.object(sys, "argv", ["package_release.py", *argv]), \
            contextlib.redirect_stdout(buf):
        code = package_release.main()
    return code, buf.getvalue()


class TransactionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = make_repo(Path(self.tmp.name) / "repo")
        self.out = self.repo / "dist" / "release" / f"vanadium-frontier-animation-{VERSION}.zip"

    def tearDown(self):
        self.tmp.cleanup()

    def leftovers(self):
        d = self.out.parent
        if not d.exists():
            return []
        return sorted(p.name for p in d.iterdir() if p.name != self.out.name)

    def test_fresh_build_passes_and_validates(self):
        code, out = run_main(self.repo, [])
        self.assertEqual(code, 0, out)
        self.assertIn("PASS", out)
        self.assertTrue(self.out.exists())
        rel = json.loads((self.repo / "data/release.json").read_text(encoding="utf-8"))
        res = rz.validate_release_zip(self.out, rel)
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(res["entries"], 9)
        self.assertEqual(self.leftovers(), [])

    def test_rebuild_identical_is_noop(self):
        code, out = run_main(self.repo, [])
        self.assertEqual(code, 0, out)
        h = sha(self.out)
        code2, out2 = run_main(self.repo, [])
        self.assertEqual(code2, 0, out2)
        self.assertIn("NO-OP / IDENTICAL", out2)
        self.assertEqual(sha(self.out), h)
        self.assertEqual(self.leftovers(), [])

    def test_existing_different_refused_by_default(self):
        code, out = run_main(self.repo, [])
        self.assertEqual(code, 0, out)
        old_sha = sha(self.out)
        # change payload -> different candidate for same version
        (self.repo / "index.html").write_text("<!doctype html><p>changed content</p>", encoding="utf-8")
        code2, out2 = run_main(self.repo, [])
        self.assertEqual(code2, 1, out2)
        self.assertIn("REFUSE TO OVERWRITE EXISTING RELEASE", out2)
        self.assertEqual(sha(self.out), old_sha)
        self.assertEqual(self.leftovers(), [])

    def test_replace_existing_backs_up_and_replaces(self):
        code, out = run_main(self.repo, [])
        self.assertEqual(code, 0, out)
        old_sha = sha(self.out)
        (self.repo / "index.html").write_text("<!doctype html><p>changed content</p>", encoding="utf-8")
        code2, out2 = run_main(self.repo, ["--replace-existing"])
        self.assertEqual(code2, 0, out2)
        self.assertNotEqual(sha(self.out), old_sha)
        backups = list((self.repo / "temp" / "m12-replace-backups").glob("*.bak"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(sha(backups[0]), old_sha)
        self.assertEqual(self.leftovers(), [])

    def _official_then_inject(self, patch_ctx):
        code, out = run_main(self.repo, [])
        self.assertEqual(code, 0, out)
        old_sha = sha(self.out)
        with patch_ctx:
            code2, out2 = run_main(self.repo, ["--replace-existing"])
        self.assertEqual(code2, 1, out2)
        self.assertIn("FAIL", out2)
        self.assertEqual(sha(self.out), old_sha, "official ZIP must stay byte-identical after failed candidate")
        self.assertEqual(self.leftovers(), [], out2)
        return out2

    def test_injection_quality_notes_wrong_metrics(self):
        orig = package_release.quality_notes
        def bad(*a, **k):
            return orig(*a, **k).replace("3.00", "9.99")
        out = self._official_then_inject(mock.patch.object(package_release, "quality_notes", side_effect=bad))
        self.assertIn("QUALITY-NOTES", out)

    def test_injection_readme_wrong_version(self):
        orig = package_release.quality_notes
        def bad(*a, **k):
            return orig(*a, **k).replace(VERSION, "v0.0.0")
        out = self._official_then_inject(mock.patch.object(package_release, "quality_notes", side_effect=bad))
        self.assertIn("QUALITY-NOTES.txt", out)

    def test_injection_references_doi_mismatch(self):
        code, out = run_main(self.repo, [])
        self.assertEqual(code, 0, out)
        old_sha = sha(self.out)
        src = json.loads((self.repo / "data/sources.json").read_text(encoding="utf-8"))
        src[0]["doi"] = "10.9999/changed-doi"
        (self.repo / "data/sources.json").write_text(json.dumps(src), encoding="utf-8")
        code2, out2 = run_main(self.repo, ["--replace-existing"])
        self.assertEqual(code2, 1, out2)
        self.assertIn("REFERENCES", out2)
        self.assertEqual(sha(self.out), old_sha)
        self.assertEqual(self.leftovers(), [])

    def test_injection_crc_error(self):
        orig = package_release.build_candidate
        def corrupt(out, payload, root_name):
            p = orig(out, payload, root_name)
            raw = bytearray(p.read_bytes())
            needle = b"fake mp4 bytes"
            i = raw.find(needle)
            assert i > 0
            raw[i] ^= 0x01
            p.write_bytes(bytes(raw))
            return p
        out = self._official_then_inject(mock.patch.object(package_release, "build_candidate", side_effect=corrupt))
        self.assertIn("CRC", out)

    def test_injection_missing_member(self):
        orig = package_release.build_candidate
        def drop(out, payload, root_name):
            return orig(out, payload[:-1], root_name)  # drop QUALITY-NOTES.txt
        out = self._official_then_inject(mock.patch.object(package_release, "build_candidate", side_effect=drop))
        self.assertIn("missing member", out)

    def test_injection_bad_sums_hash(self):
        def bad_build(out, payload, root_name):
            out.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp_name = tempfile.mkstemp(prefix=".bad.", suffix=".tmp", dir=str(out.parent))
            import os
            os.close(fd)
            tmp = Path(tmp_name)
            with zipfile.ZipFile(tmp, "w") as z:
                for arc, _, data, comp in payload:
                    z.writestr(f"{root_name}/{arc}", data)
                sums = "".join(f"{'0'*64}  {arc}\n" for arc, _, _, _ in payload)
                z.writestr(f"{root_name}/SHA256SUMS.txt", sums)
            return tmp
        out = self._official_then_inject(mock.patch.object(package_release, "build_candidate", side_effect=bad_build))
        self.assertIn("hash mismatch", out)

    def test_unique_temp_candidate_names(self):
        payload = [("README.txt", "x", b"a", zipfile.ZIP_STORED)]
        p1 = package_release.build_candidate(self.out, payload, "root")
        p2 = package_release.build_candidate(self.out, payload, "root")
        try:
            self.assertNotEqual(p1, p2)
            self.assertTrue(p1.exists() and p2.exists())
            self.assertEqual(p1.parent, self.out.parent)
        finally:
            for p in (p1, p2):
                if p.exists():
                    p.unlink()


if __name__ == "__main__":
    unittest.main()
