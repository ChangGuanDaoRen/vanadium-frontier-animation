#!/usr/bin/env python3
"""release_zip.py (M12) — single, shared validation contract for the release ZIP.

Used by:
  - tools/package_release.py     (validate the candidate ZIP BEFORE any promotion; never extractall)
  - tools/check_final_assets.py  (validate the official ZIP without extracting)
  - tools/classroom_preflight.py (validate the official ZIP without extracting)
  - tests/test_release_zip.py, tests/test_release_transaction.py

Design rules (M12):
  - ALL member metadata (names, duplicates, case collisions, path traversal, absolute/Windows paths,
    backslashes, empty segments, directory entries, symlinks / irregular file types, forbidden files)
    is validated from ZipInfo BEFORE any member data is read (no extractall, no filesystem writes).
  - Then CRC (testzip), internal SHA256SUMS.txt (format, uniqueness, completeness, hashes,
    SHA256SUMS.txt never lists itself), version consistency (root dir / README / QUALITY-NOTES),
    optional expected source hashes and content checks (protocols references, quality markers).
  - Pure standard library.
"""
from __future__ import annotations

import hashlib
import os
import re
import stat
import uuid
import zipfile
from pathlib import Path

EXPECTED_MEMBERS = [
    "README.txt",
    "vanadium-frontier-animation.mp4",
    "vanadium-frontier-animation.srt",
    "index.html",
    "REFERENCES.txt",
    "CLASSROOM-HANDOUT.pdf",
    "QUALITY-NOTES.txt",
    "audio/vanadium_voiceover_48k_mono.wav",
    "SHA256SUMS.txt",
]
PAYLOAD_MEMBERS = [m for m in EXPECTED_MEMBERS if m != "SHA256SUMS.txt"]
FORBIDDEN_SUFFIX = {
    ".mp3", ".py", ".js", ".mjs", ".ts", ".png", ".jpg", ".jpeg", ".gif", ".bmp",
    ".log", ".tmp", ".bak", ".zip", ".git",
}
SUMS_RE = re.compile(r"^([0-9a-f]{64})  (.+)$")
DRIVE_RE = re.compile(r"^[A-Za-z]:")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(Path(p).read_bytes())


def atomic_write_text(path: Path, text: str) -> None:
    """Write text via a unique temp file in the same directory + fsync + atomic os.replace."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass
        raise


def _path_problems(name: str, root: str) -> list[str]:
    out = []
    if not name:
        return ["empty member name"]
    if name.startswith("/") or name.startswith("\\"):
        out.append(f"absolute path: {name!r}")
    if DRIVE_RE.match(name):
        out.append(f"windows drive path: {name!r}")
    if "\\" in name:
        out.append(f"backslash in path: {name!r}")
    if "\x00" in name:
        out.append(f"NUL byte in path: {name!r}")
    if name.endswith("/"):
        out.append(f"directory entry not allowed: {name!r}")
        return out
    parts = name.split("/")
    if any(p == "" for p in parts):
        out.append(f"empty path segment: {name!r}")
    if any(p == ".." for p in parts):
        out.append(f"path traversal '..': {name!r}")
    if any(p == "." for p in parts):
        out.append(f"'.' segment: {name!r}")
    if parts[0] != root or len(parts) < 2:
        out.append(f"member outside root dir {root!r}: {name!r}")
    return out


def _forbidden(name: str) -> str | None:
    parts = name.split("/")
    base = parts[-1]
    low = name.lower()
    if base.startswith("."):
        return f"hidden file: {name!r}"
    if ".git" in low or "node_modules" in low:
        return f"vcs/cache path: {name!r}"
    suf = Path(base).suffix.lower()
    if suf in FORBIDDEN_SUFFIX:
        return f"forbidden file type {suf}: {name!r}"
    return None


def inspect_release_zip(zip_path, expected_version: str | None = None, expected_root: str | None = None,
                        expected_members: list[str] | None = None,
                        verify_internal_sums: bool = True,
                        expected_hashes: dict[str, str] | None = None) -> dict:
    """Structurally validate a release ZIP in memory (no extraction).

    All metadata checks run over ZipInfo BEFORE any file data is read. Member bytes are only read
    after the archive passed path/duplicate/type checks.
    """
    zip_path = Path(zip_path)
    expected_members = list(expected_members or EXPECTED_MEMBERS)
    root = expected_root or (f"vanadium-frontier-animation-{expected_version}" if expected_version else None)
    res = {
        "ok": False, "zip_path": str(zip_path), "version": expected_version, "root": root,
        "entries": 0, "crc_ok": False, "paths_safe": True,
        "duplicates": [], "missing": [], "extra": [], "hash_errors": [],
        "forbidden_entries": [], "errors": [], "names": [], "data": {},
    }
    errors = res["errors"]
    if not zip_path.exists():
        errors.append(f"zip missing: {zip_path}")
        return res
    if not root:
        errors.append("expected root/version not given")
        return res
    try:
        zf = zipfile.ZipFile(zip_path, "r")
    except (zipfile.BadZipFile, OSError) as e:
        errors.append(f"cannot open zip: {e}")
        return res
    with zf:
        infos = zf.infolist()
        names = [i.filename for i in infos]
        res["entries"] = len(names)
        res["names"] = names

        # ---- 1. metadata-only checks (before any read) ----
        seen: set[str] = set()
        folded: dict[str, str] = {}
        rel_names: list[str] = []
        for info in infos:
            name = info.filename
            for p in _path_problems(name, root):
                res["paths_safe"] = False
                errors.append(p)
            # duplicate raw name
            if name in seen:
                res["duplicates"].append(name)
                errors.append(f"duplicate member name: {name!r}")
            seen.add(name)
            # case-fold collision (e.g. README.txt vs readme.txt)
            low = name.lower()
            if low in folded and folded[low] != name:
                res["duplicates"].append(f"{folded[low]} / {name}")
                errors.append(f"case-fold collision: {folded[low]!r} vs {name!r}")
            folded.setdefault(low, name)
            # member type / symlink / irregular
            mode = info.external_attr >> 16
            ftype = stat.S_IFMT(mode) if mode else 0
            if ftype == stat.S_IFLNK:
                res["paths_safe"] = False
                errors.append(f"symlink member not allowed: {name!r}")
            elif ftype not in (0, stat.S_IFREG):
                res["paths_safe"] = False
                errors.append(f"irregular member type {oct(ftype)}: {name!r}")
            if info.is_dir():
                res["paths_safe"] = False
                errors.append(f"directory entry not allowed: {name!r}")
            fb = _forbidden(name)
            if fb:
                res["forbidden_entries"].append(name)
                errors.append(f"forbidden entry: {fb}")
            if name.startswith(root + "/"):
                rel = name[len(root) + 1:]
                if rel:
                    rel_names.append(rel)

        expected_set = set(expected_members)
        rel_set = set(rel_names)
        res["missing"] = sorted(expected_set - rel_set)
        res["extra"] = sorted(rel_set - expected_set)
        for m in res["missing"]:
            errors.append(f"missing member: {root}/{m}")
        for x in res["extra"]:
            errors.append(f"unexpected member: {root}/{x}")
        if len(names) != len(expected_members):
            errors.append(f"entry count {len(names)} != expected {len(expected_members)}")

        # ---- 2. CRC ----
        bad = zf.testzip()
        res["crc_ok"] = bad is None
        if bad is not None:
            errors.append(f"CRC failure: {bad}")

        # Stop before reading contents if the archive layout is unsafe/duplicated.
        safe_to_read = res["paths_safe"] and not res["duplicates"] and not res["extra"] and not res["forbidden_entries"]
        if not safe_to_read:
            errors.append("archive layout unsafe; member contents not read")
            return res

        # ---- 3. read members (in memory only) ----
        data: dict[str, bytes] = {}
        read_ok = True
        for rel in PAYLOAD_MEMBERS + (["SHA256SUMS.txt"] if "SHA256SUMS.txt" in rel_set else []):
            if rel in rel_set:
                full = f"{root}/{rel}"
                if full in seen:
                    try:
                        data[rel] = zf.read(full)
                    except (zipfile.BadZipFile, OSError, RuntimeError) as e:
                        res["crc_ok"] = False
                        read_ok = False
                        errors.append(f"cannot read {rel}: {e}")
        res["data"] = data
        if not read_ok:
            return res

        # ---- 4. internal SHA256SUMS.txt ----
        sums_raw = data.get("SHA256SUMS.txt")
        res["sums_ok"] = False
        if sums_raw is None:
            errors.append("SHA256SUMS.txt missing")
        elif verify_internal_sums:
            try:
                text = sums_raw.decode("utf-8")
            except UnicodeDecodeError:
                text = ""
                errors.append("SHA256SUMS.txt is not valid UTF-8")
            sums: dict[str, str] = {}
            sum_lines = 0
            for ln, line in enumerate(text.splitlines(), 1):
                if not line.strip():
                    continue
                sum_lines += 1
                m = SUMS_RE.match(line)
                if not m:
                    errors.append(f"SHA256SUMS.txt line {ln}: malformed (expected '<64hex>  <name>')")
                    continue
                digest, rel = m.group(1), m.group(2)
                if rel not in expected_set:
                    res["hash_errors"].append(f"{rel}: unexpected entry in SHA256SUMS.txt")
                    errors.append(f"SHA256SUMS.txt lists unexpected entry {rel!r}")
                    continue
                if rel == "SHA256SUMS.txt":
                    res["hash_errors"].append("SHA256SUMS.txt must not list itself")
                    errors.append("SHA256SUMS.txt must not list itself")
                    continue
                if rel in sums:
                    res["hash_errors"].append(f"{rel}: duplicate SHA256SUMS.txt entry")
                    errors.append(f"SHA256SUMS.txt duplicate entry {rel!r}")
                    continue
                sums[rel] = digest
            for rel in sorted(set(PAYLOAD_MEMBERS) - set(sums)):
                res["hash_errors"].append(f"{rel}: missing from SHA256SUMS.txt")
                errors.append(f"SHA256SUMS.txt missing entry for {rel}")
            for rel, digest in sums.items():
                if rel not in data:
                    errors.append(f"SHA256SUMS.txt entry {rel!r} not present in zip")
                    continue
                actual = sha256_bytes(data[rel])
                if actual != digest:
                    res["hash_errors"].append(f"{rel}: SHA-256 mismatch")
                    errors.append(f"SHA256SUMS.txt hash mismatch for {rel}")
            if len(sums) != len(PAYLOAD_MEMBERS):
                errors.append(f"SHA256SUMS.txt covers {len(sums)} files, expected {len(PAYLOAD_MEMBERS)}")
            res["sums_ok"] = not any("SHA256SUMS" in e or "hash mismatch" in e for e in errors)

        # ---- 5. expected source hashes (parity with working tree payload) ----
        if expected_hashes:
            for rel, want in expected_hashes.items():
                if rel not in data:
                    res["hash_errors"].append(f"{rel}: missing in zip (expected hash given)")
                    errors.append(f"zip member {rel} missing for source hash comparison")
                elif sha256_bytes(data[rel]) != want:
                    res["hash_errors"].append(f"{rel}: zip content != source hash")
                    errors.append(f"zip member {rel} content does not match source file")

        # ---- 6. version consistency (root is already fixed; README / QUALITY-NOTES) ----
        if expected_version:
            rd = data.get("README.txt", b"").decode("utf-8", errors="replace")
            if expected_version not in rd:
                errors.append(f"README.txt does not mention release version {expected_version}")
            qn = data.get("QUALITY-NOTES.txt", b"").decode("utf-8", errors="replace")
            if expected_version not in qn:
                errors.append(f"QUALITY-NOTES.txt does not mention release version {expected_version}")

    res["ok"] = not errors
    return res


def content_errors(data: dict[str, bytes], expected_version: str, sources: list[dict] | None = None,
                   pron: list[dict] | None = None, metrics: dict | None = None) -> list[str]:
    """Content marker checks on already-validated member bytes (README / REFERENCES / QUALITY-NOTES)."""
    errors: list[str] = []
    rd = data.get("README.txt", b"").decode("utf-8", errors="replace")
    if expected_version not in rd:
        errors.append("README.txt missing release version")
    refs = data.get("REFERENCES.txt", b"").decode("utf-8", errors="replace")
    if sources is not None:
        for s in sources:
            if not s.get("full_text_verified"):
                continue
            sid = s["source_id"]
            if sid not in refs:
                errors.append(f"REFERENCES.txt missing {sid}")
            if s.get("doi") and s["doi"] not in refs:
                errors.append(f"REFERENCES.txt DOI for {sid} does not match sources.json")
            if s.get("title") and s["title"] not in refs:
                errors.append(f"REFERENCES.txt title for {sid} does not match sources.json")
        for s in sources:
            if not s.get("full_text_verified") and s["source_id"] in refs:
                errors.append(f"REFERENCES.txt must not include unverified {s['source_id']}")
    for bad in ("质子电导率 0.015", "简单筛分已经证明"):
        if bad in refs:
            errors.append(f"REFERENCES.txt contains forbidden claim {bad!r}")
    qn = data.get("QUALITY-NOTES.txt", b"").decode("utf-8", errors="replace")
    if expected_version not in qn:
        errors.append("QUALITY-NOTES.txt missing release version")
    if metrics is not None:
        for needle in (f"{metrics['avg_speech_rate']:.2f}", f"{metrics['presentation_rate']:.2f}"):
            if needle not in qn:
                errors.append(f"QUALITY-NOTES.txt missing computed metric {needle}")
        gap = metrics.get("gaps_total_sec")
        if gap is not None and f"{float(gap):g}" not in qn and f"{float(gap):.1f}" not in qn:
            errors.append(f"QUALITY-NOTES.txt missing computed pauses total {gap}")
    if pron is not None:
        spoken = [t for t in pron if t.get("spoken_in_audio")]
        if any(t.get("tts_verification_status") == "failed_audio_review" for t in spoken):
            marker = "REVIEW REQUIRED"
        elif any(t.get("tts_verification_status") == "pending_audio_test" for t in spoken):
            marker = "PENDING"
        else:
            marker = "ALL VERIFIED"
        if marker not in qn:
            errors.append(f"QUALITY-NOTES.txt missing review status marker {marker!r}")
    return errors


def validate_release_zip(zip_path, release: dict, sources: list[dict] | None = None,
                         expected_hashes: dict[str, str] | None = None,
                         pron: list[dict] | None = None, metrics: dict | None = None,
                         check_zip_filename: bool = True) -> dict:
    """Full release ZIP validation: release.json metadata consistency + archive safety + content."""
    zip_path = Path(zip_path)
    version = release.get("release_version", "")
    root = release.get("zip_root") or f"vanadium-frontier-animation-{version}"
    meta_errors: list[str] = []
    if not version:
        meta_errors.append("release.json missing release_version")
    expected_zip_name = f"vanadium-frontier-animation-{version}.zip"
    if release.get("zip_name") and release["zip_name"] != expected_zip_name:
        meta_errors.append(f"release.json zip_name {release.get('zip_name')!r} != {expected_zip_name!r}")
    if release.get("zip_root") and release["zip_root"] != f"vanadium-frontier-animation-{version}":
        meta_errors.append(f"release.json zip_root {release.get('zip_root')!r} != vanadium-frontier-animation-{version}")
    if check_zip_filename and zip_path.name != expected_zip_name:
        meta_errors.append(f"zip filename {zip_path.name!r} != {expected_zip_name!r}")
    res = inspect_release_zip(zip_path, expected_version=version, expected_root=root,
                              expected_members=EXPECTED_MEMBERS, verify_internal_sums=True,
                              expected_hashes=expected_hashes)
    if res.get("data"):
        res["errors"].extend(content_errors(res["data"], version, sources=sources, pron=pron, metrics=metrics))
    res["errors"].extend(meta_errors)
    # de-duplicate, keep order
    seen = set()
    res["errors"] = [e for e in res["errors"] if not (e in seen or seen.add(e))]
    res["ok"] = not res["errors"]
    return res


__all__ = ["EXPECTED_MEMBERS", "PAYLOAD_MEMBERS", "FORBIDDEN_SUFFIX", "sha256_bytes", "sha256_file",
           "atomic_write_text", "inspect_release_zip", "content_errors", "validate_release_zip"]
