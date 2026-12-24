#!/usr/bin/env python3
"""package_release.py — build dist/release/vanadium-frontier-animation-v1.0.0.zip (M9).

Uses only the Python standard library (zipfile/hashlib).
Contents:
  <root>/README.txt
  <root>/index.html
  <root>/vanadium-frontier-animation.mp4
  <root>/vanadium-frontier-animation.srt
  <root>/audio/vanadium_voiceover_48k_mono.wav
  <root>/SHA256SUMS.txt   (sha256 of the payload files, relative to <root>)

After writing, the script re-opens the zip, runs testzip() (CRC check), extracts it to
temp/m9-zip-check/, and verifies every extracted file's SHA-256 against the sources.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1.0.0"
ROOT_DIR = f"vanadium-frontier-animation-{VERSION}"
OUT = ROOT / "dist" / "release" / f"vanadium-frontier-animation-{VERSION}.zip"
EXTRACT = ROOT / "temp" / "m9-zip-check"

PAYLOAD = [
    ("tools/release_readme.txt", "README.txt", zipfile.ZIP_DEFLATED),
    ("index.html", "index.html", zipfile.ZIP_DEFLATED),
    ("dist/vanadium-frontier-animation.mp4", "vanadium-frontier-animation.mp4", zipfile.ZIP_STORED),
    ("dist/vanadium-frontier-animation.srt", "vanadium-frontier-animation.srt", zipfile.ZIP_DEFLATED),
    ("dist/audio/vanadium_voiceover_48k_mono.wav", "audio/vanadium_voiceover_48k_mono.wav", zipfile.ZIP_STORED),
]


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def main() -> int:
    errors: list[str] = []
    for src, _, _ in PAYLOAD:
        if not (ROOT / src).exists():
            errors.append(f"missing payload source {src}")
    if errors:
        for e in errors:
            print("ERROR", e)
        return 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        OUT.unlink()

    sums_lines = []
    for src, arc, _ in PAYLOAD:
        sums_lines.append(f"{sha_file(ROOT / src)}  {arc}")
    sums_text = "\n".join(sums_lines) + "\n"

    with zipfile.ZipFile(OUT, "w") as z:
        for src, arc, comp in PAYLOAD:
            z.write(ROOT / src, f"{ROOT_DIR}/{arc}", compress_type=comp)
        z.writestr(f"{ROOT_DIR}/SHA256SUMS.txt", sums_text, compress_type=zipfile.ZIP_DEFLATED)

    # verify: CRC + extract + hash comparison
    if EXTRACT.exists():
        shutil.rmtree(EXTRACT)
    EXTRACT.mkdir(parents=True)
    with zipfile.ZipFile(OUT, "r") as z:
        bad = z.testzip()
        if bad is not None:
            print("ERROR zip CRC failed on", bad)
            return 1
        names = z.namelist()
        z.extractall(EXTRACT)

    extracted_root = EXTRACT / ROOT_DIR
    for src, arc, _ in PAYLOAD:
        ex = extracted_root / arc
        if not ex.exists():
            errors.append(f"extracted file missing: {arc}")
        elif sha_file(ex) != sha_file(ROOT / src):
            errors.append(f"extracted hash mismatch: {arc}")
    if (extracted_root / "SHA256SUMS.txt").read_text(encoding="utf-8") != sums_text:
        errors.append("SHA256SUMS.txt mismatch after extraction")

    zip_sha = sha_file(OUT)
    size = OUT.stat().st_size
    print("PASS" if not errors else "FAIL")
    print(f"zip={OUT}")
    print(f"zip_size_bytes={size} zip_size_mb={size / 1048576:.2f} zip_sha256={zip_sha}")
    print(f"entries={len(names)}")
    for n in names:
        print(" ", n)
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
