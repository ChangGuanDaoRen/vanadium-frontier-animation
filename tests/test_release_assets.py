#!/usr/bin/env python3
"""Tests for release metadata, ZIP integrity and MP4 colour metadata (M11.7/M11.9/M11.11)."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import release_state    # noqa: E402
import quality_metrics  # noqa: E402
import audio_review_lib as lib  # noqa: E402


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


class ReleaseAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release = json.loads((ROOT / "data" / "release.json").read_text(encoding="utf-8"))
        cls.zip_path = ROOT / cls.release["zip_path"]
        cls.mp4 = ROOT / "dist" / "vanadium-frontier-animation.mp4"

    def test_release_json_fields_and_version(self):
        r = self.release
        self.assertEqual(r["release_version"], "v1.0.2")
        self.assertIn("v1.0.2", r["zip_name"])
        self.assertIn("v1.0.2", r["zip_root"])
        self.assertEqual(r["release_date"], "2026-12-24")
        self.assertIn("v1.0.0", [p["release_version"] for p in r["previous_releases"]])
        self.assertIn("v1.0.1", [p["release_version"] for p in r["previous_releases"]])
        self.assertTrue(r.get("media_container_metadata_changed"))
        self.assertFalse(r.get("encoded_streams_changed"))
        self.assertFalse(r.get("visual_content_changed"))
        self.assertEqual(release_state.derive()["problems"], [])

    def test_previous_release_zips_untouched(self):
        for prev in self.release["previous_releases"]:
            p = ROOT / prev["zip_path"]
            self.assertTrue(p.exists(), prev["zip_path"])
            self.assertEqual(sha(p), prev["zip_sha256"], f"{prev['release_version']} zip hash changed")
        self.assertEqual(sha(ROOT / "dist/release/vanadium-frontier-animation-v1.0.0.zip"),
                         "03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b")
        self.assertEqual(sha(ROOT / "dist/release/vanadium-frontier-animation-v1.0.1.zip"),
                         "7fdf6089de40abfa3e746bf558b1547b75ff12e9c09a3bd5f1238719c7d94e9f")

    def test_current_zip_entries_and_hashes(self):
        self.assertTrue(self.zip_path.exists())
        root = self.release["zip_root"]
        with zipfile.ZipFile(self.zip_path) as z:
            self.assertIsNone(z.testzip())
            names = set(z.namelist())
            for n in ("README.txt", "vanadium-frontier-animation.mp4", "vanadium-frontier-animation.srt", "index.html",
                      "REFERENCES.txt", "CLASSROOM-HANDOUT.pdf", "QUALITY-NOTES.txt", "SHA256SUMS.txt",
                      "audio/vanadium_voiceover_48k_mono.wav"):
                self.assertIn(f"{root}/{n}", names)
            self.assertEqual(len(names), 9)
            # internal SHA256SUMS must match zip contents
            sums = z.read(f"{root}/SHA256SUMS.txt").decode("utf-8")
            for line in sums.strip().splitlines():
                h, arc = line.split("  ", 1)
                self.assertEqual(hashlib.sha256(z.read(f"{root}/{arc}")).hexdigest(), h, arc)
            mp4_in_zip = z.read(f"{root}/vanadium-frontier-animation.mp4")
            self.assertEqual(hashlib.sha256(mp4_in_zip).hexdigest(), sha(self.mp4))
            qn = z.read(f"{root}/QUALITY-NOTES.txt").decode("utf-8")
            m = quality_metrics.compute_files(ROOT)
            self.assertIn(f"{m['avg_speech_rate']:.2f}", qn)
            self.assertIn(f"{m['presentation_rate']:.2f}", qn)
            self.assertIn("PENDING", qn)
            refs = z.read(f"{root}/REFERENCES.txt").decode("utf-8")
            self.assertNotIn("S-004", refs)
            self.assertIn("S-001", refs)

    def test_mp4_color_metadata_bt709(self):
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=codec_name,pix_fmt,color_range,color_space,color_primaries,color_transfer,nb_frames,r_frame_rate",
                              "-of", "json", str(self.mp4)], capture_output=True, text=True).stdout
        v = json.loads(out)["streams"][0]
        self.assertEqual(v["color_range"], "tv")
        self.assertEqual(v["color_space"], "bt709")
        self.assertEqual(v["color_primaries"], "bt709")
        self.assertEqual(v["color_transfer"], "bt709")
        self.assertEqual(v["codec_name"], "h264")
        self.assertEqual(v["pix_fmt"], "yuv420p")
        self.assertEqual(int(v["nb_frames"]), 2596)

    def test_release_state_matches_declared(self):
        d = release_state.derive()
        self.assertEqual(d["derived_release_status"], self.release["release_status"])
        self.assertEqual(d["derived_audio_review_status"], self.release["audio_review_status"])
        self.assertEqual(list(d["warnings"]), list(self.release["warnings"]))
        self.assertEqual(d["audio_overall"], "PENDING")
        self.assertEqual(d["metrics"]["avg_speech_rate"], 4.5)
        self.assertEqual(len(d["metrics"]["lines_over_cap"]), 6)


if __name__ == "__main__":
    unittest.main()
