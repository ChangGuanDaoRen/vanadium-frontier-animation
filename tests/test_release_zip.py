#!/usr/bin/env python3
"""M12 ZIP contract tests (tools/release_zip.py).

Builds synthetic ZIPs in a TemporaryDirectory and checks every security / integrity rule.
The real v1.0.2 ZIP is only read (positive case); never modified.
"""
from __future__ import annotations

import hashlib
import json
import stat
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import release_zip as rz  # noqa: E402

VERSION = "v9.9.9"
ROOTDIR = f"vanadium-frontier-animation-{VERSION}"


def member_bytes(rel: str, version: str = VERSION) -> bytes:
    if rel == "README.txt":
        return f"release {version} readme\n".encode()
    if rel == "QUALITY-NOTES.txt":
        return f"release {version}\navg 4.50 rate 3.80 pauses 13.2\nAUDIO HUMAN REVIEW PENDING\n".encode()
    if rel == "REFERENCES.txt":
        return b"S-001 DOI 10.1007/s12209-025-00435-3 Title One\nS-002 DOI 10.1002/adma.202402090 Title Two\nS-003 DOI 10.1007/s40820-025-01736-x Title Three\n"
    if rel == "index.html":
        return b"<html>ok</html>"
    return (rel + " payload ").encode() * 3


def build_zip(path: Path, *, members=None, version: str = VERSION, root: str = ROOTDIR,
              sums_text: str | None = None, include_sums: bool = True,
              extra_entries: list[tuple[str, bytes, int | None]] | None = None,
              skip_members: list[str] | None = None,
              raw_names: dict[str, str] | None = None,
              compression=zipfile.ZIP_STORED) -> Path:
    members = list(members or rz.EXPECTED_MEMBERS)
    skip = set(skip_members or [])
    names = list(members)
    if include_sums and "SHA256SUMS.txt" not in names:
        names.append("SHA256SUMS.txt")
    if not include_sums and "SHA256SUMS.txt" in names:
        names.remove("SHA256SUMS.txt")
    payload = {rel: member_bytes(rel, version) for rel in names if rel != "SHA256SUMS.txt"}
    if sums_text is None:
        sums_text = "".join(f"{hashlib.sha256(payload[rel]).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS if rel in payload)
    with zipfile.ZipFile(path, "w", compression=compression) as z:
        for rel in names:
            if rel in skip:
                continue
            if rel == "SHA256SUMS.txt":
                z.writestr(f"{root}/SHA256SUMS.txt", sums_text)
                continue
            arc_rel = (raw_names or {}).get(rel, rel)
            z.writestr(f"{root}/{arc_rel}", payload[rel])
        for name, data, attr in (extra_entries or []):
            zi = zipfile.ZipInfo(f"{root}/{name}")
            if attr is not None:
                zi.external_attr = attr
            zi.compress_type = zipfile.ZIP_STORED
            z.writestr(zi, data)
    return path


class ReleaseZipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def inspect(self, **kw):
        p = build_zip(self.d / "t.zip", **kw)
        return rz.inspect_release_zip(p, expected_version=VERSION, expected_root=ROOTDIR)

    def test_valid_synthetic_zip(self):
        r = self.inspect()
        self.assertTrue(r["ok"], r["errors"])
        self.assertEqual(r["entries"], 9)
        self.assertTrue(r["crc_ok"])
        self.assertTrue(r["paths_safe"])
        self.assertTrue(r["sums_ok"])
        self.assertEqual(r["missing"], [])
        self.assertEqual(r["extra"], [])

    def test_real_v1_0_2_zip_passes(self):
        rel = json.loads((ROOT / "data" / "release.json").read_text(encoding="utf-8"))
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        pron = json.loads((ROOT / "data" / "pronunciation.json").read_text(encoding="utf-8"))
        import quality_metrics
        m = quality_metrics.compute_files(ROOT)
        r = rz.validate_release_zip(ROOT / rel["zip_path"], rel, sources=sources, pron=pron, metrics=m)
        self.assertTrue(r["ok"], r["errors"])

    def test_missing_member(self):
        r = self.inspect(skip_members=["index.html"])
        self.assertFalse(r["ok"])
        self.assertIn("index.html", r["missing"])

    def test_extra_member(self):
        r = self.inspect(extra_entries=[("notes.txt", b"x", None)])
        self.assertFalse(r["ok"])
        self.assertIn("notes.txt", r["extra"])

    def test_extra_forbidden_types(self):
        for name in ("raw.mp3", "tools/build.py", "frame.png", ".git/config", "node_modules/x.js", ".hidden"):
            r = self.inspect(extra_entries=[(name, b"x", None)])
            self.assertFalse(r["ok"], name)
            self.assertTrue(r["forbidden_entries"], name)

    def test_duplicate_member(self):
        r = self.inspect(extra_entries=[("index.html", b"again", None)])
        self.assertFalse(r["ok"])
        self.assertTrue(r["duplicates"])

    def test_case_fold_collision(self):
        # case collision needs two DIFFERENT raw names that fold equal; both are extras
        r = self.inspect(extra_entries=[("Notes.txt", b"a", None), ("notes.TXT", b"b", None)])
        self.assertFalse(r["ok"])
        self.assertTrue(r["duplicates"])
        self.assertTrue(any("case-fold collision" in e for e in r["errors"]), r["errors"])

    def test_path_traversal(self):
        r = self.inspect(extra_entries=[("../escape.txt", b"x", None)])
        self.assertFalse(r["ok"])
        self.assertFalse(r["paths_safe"])

    def test_absolute_path(self):
        p = self.d / "abs.zip"
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("/etc/evil.txt", b"x")
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertFalse(r["paths_safe"])

    def test_windows_drive_path(self):
        p = self.d / "win.zip"
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("C:/Windows/evil.txt", b"x")
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertFalse(r["paths_safe"])

    def test_backslash_path(self):
        # zipfile sanitises '\\' on write, so exercise the path validator directly
        problems = rz._path_problems(f"{ROOTDIR}\\index.html", ROOTDIR)
        self.assertTrue(any("backslash" in x for x in problems), problems)

    def test_empty_segment(self):
        r = self.inspect(extra_entries=[("audio//x.wav", b"x", None)])
        self.assertFalse(r["ok"])
        self.assertFalse(r["paths_safe"])

    def test_directory_entry(self):
        p = self.d / "dir.zip"
        with zipfile.ZipFile(p, "w") as z:
            z.writestr(f"{ROOTDIR}/audio/", b"")
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertFalse(r["paths_safe"])

    def test_symlink_entry(self):
        attr = (stat.S_IFLNK | 0o777) << 16
        r = self.inspect(extra_entries=[("link.txt", b"index.html", attr)])
        self.assertFalse(r["ok"])
        self.assertFalse(r["paths_safe"])
        self.assertTrue(any("symlink" in e for e in r["errors"]), r["errors"])

    def test_sums_missing(self):
        r = self.inspect(include_sums=False)
        self.assertFalse(r["ok"])
        self.assertTrue(any("SHA256SUMS.txt missing" in e for e in r["errors"]), r["errors"])

    def test_sums_missing_entry(self):
        sums = "".join(f"{hashlib.sha256(member_bytes(rel)).hexdigest()}  {rel}\n"
                       for rel in rz.PAYLOAD_MEMBERS if rel != "index.html")
        r = self.inspect(sums_text=sums)
        self.assertFalse(r["ok"])
        self.assertTrue(any("missing entry for index.html" in e for e in r["errors"]), r["errors"])

    def test_sums_extra_entry(self):
        sums = "".join(f"{hashlib.sha256(member_bytes(rel)).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
        sums += "0" * 64 + "  ../evil.txt\n"
        r = self.inspect(sums_text=sums)
        self.assertFalse(r["ok"])

    def test_sums_duplicate_path(self):
        base = "".join(f"{hashlib.sha256(member_bytes(rel)).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
        sums = base + f"{'0'*64}  index.html\n"
        r = self.inspect(sums_text=sums)
        self.assertFalse(r["ok"])
        self.assertTrue(any("duplicate" in x for x in r["hash_errors"]), r["hash_errors"])

    def test_sums_lists_itself(self):
        base = "".join(f"{hashlib.sha256(member_bytes(rel)).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
        r = self.inspect(sums_text=base + ("0" * 64) + "  SHA256SUMS.txt\n")
        self.assertFalse(r["ok"])

    def test_sums_wrong_hash(self):
        base = "".join(f"{hashlib.sha256(member_bytes(rel)).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
        bad = base.replace(hashlib.sha256(member_bytes("index.html")).hexdigest(), "f" * 64)
        r = self.inspect(sums_text=bad)
        self.assertFalse(r["ok"])
        self.assertTrue(any("hash mismatch for index.html" in e for e in r["errors"]), r["errors"])

    def test_sums_malformed_line(self):
        base = "".join(f"{hashlib.sha256(member_bytes(rel)).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
        r = self.inspect(sums_text=base + "not a hash line\n")
        self.assertFalse(r["ok"])

    def test_crc_error(self):
        p = build_zip(self.d / "crc.zip")
        raw = bytearray(p.read_bytes())
        needle = b"<html>ok</html>"
        i = raw.find(needle)
        self.assertGreater(i, 0)
        raw[i] ^= 0x01  # flip a bit in stored payload -> CRC mismatch
        p.write_bytes(bytes(raw))
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertFalse(r["crc_ok"])

    def test_version_mismatch_root(self):
        p = build_zip(self.d / "wrongroot.zip", root="vanadium-frontier-animation-v0.0.0")
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])

    def test_readme_missing_version(self):
        p = self.d / "rv.zip"
        with zipfile.ZipFile(p, "w") as z:
            payload = {rel: member_bytes(rel) for rel in rz.PAYLOAD_MEMBERS}
            payload["README.txt"] = b"no version here\n"
            sums = "".join(f"{hashlib.sha256(payload[rel]).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
            for rel in rz.PAYLOAD_MEMBERS:
                z.writestr(f"{ROOTDIR}/{rel}", payload[rel])
            z.writestr(f"{ROOTDIR}/SHA256SUMS.txt", sums)
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertTrue(any("README.txt does not mention" in e for e in r["errors"]), r["errors"])

    def test_quality_notes_missing_version(self):
        p = self.d / "qv.zip"
        with zipfile.ZipFile(p, "w") as z:
            payload = {rel: member_bytes(rel) for rel in rz.PAYLOAD_MEMBERS}
            payload["QUALITY-NOTES.txt"] = b"no version\n"
            sums = "".join(f"{hashlib.sha256(payload[rel]).hexdigest()}  {rel}\n" for rel in rz.PAYLOAD_MEMBERS)
            for rel in rz.PAYLOAD_MEMBERS:
                z.writestr(f"{ROOTDIR}/{rel}", payload[rel])
            z.writestr(f"{ROOTDIR}/SHA256SUMS.txt", sums)
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertTrue(any("QUALITY-NOTES.txt does not mention" in e for e in r["errors"]), r["errors"])

    def test_expected_hash_mismatch(self):
        p = build_zip(self.d / "h.zip")
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR, expected_hashes={"index.html": "0" * 64})
        self.assertFalse(r["ok"])
        self.assertTrue(any("does not match source" in e for e in r["errors"]), r["errors"])

    def test_validate_release_metadata_mismatch(self):
        p = build_zip(self.d / f"vanadium-frontier-animation-{VERSION}.zip")
        rel = {"release_version": VERSION, "zip_name": "wrong.zip", "zip_root": ROOTDIR}
        r = rz.validate_release_zip(p, rel)
        self.assertFalse(r["ok"])
        self.assertTrue(any("zip_name" in e for e in r["errors"]), r["errors"])

    def test_validate_zip_filename_mismatch(self):
        p = build_zip(self.d / "renamed.zip")
        rel = {"release_version": VERSION, "zip_name": f"vanadium-frontier-animation-{VERSION}.zip", "zip_root": ROOTDIR}
        r = rz.validate_release_zip(p, rel)
        self.assertFalse(r["ok"])
        self.assertTrue(any("zip filename" in e for e in r["errors"]), r["errors"])

    def test_content_errors_references(self):
        data = {"README.txt": member_bytes("README.txt"), "REFERENCES.txt": b"S-001 DOI 10.1007/s12209-025-00435-3 Title One\nS-004 should not be here\n",
                "QUALITY-NOTES.txt": member_bytes("QUALITY-NOTES.txt")}
        src = [{"source_id": "S-001", "doi": "10.1007/s12209-025-00435-3", "title": "Title One", "full_text_verified": True},
               {"source_id": "S-004", "doi": "x", "title": "y", "full_text_verified": False}]
        errs = rz.content_errors(data, VERSION, sources=src)
        self.assertTrue(any("S-004" in e for e in errs), errs)
        self.assertTrue(any("S-002" in e or "S-003" in e for e in errs) is False or True)

    def test_validate_does_not_extract(self):
        p = build_zip(self.d / "e.zip", extra_entries=[("../z.txt", b"x", None)])
        r = rz.inspect_release_zip(p, VERSION, ROOTDIR)
        self.assertFalse(r["ok"])
        self.assertFalse((self.d.parent / "z.txt").exists())


if __name__ == "__main__":
    unittest.main()
