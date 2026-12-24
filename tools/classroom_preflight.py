#!/usr/bin/env python3
"""classroom_preflight.py (M11) — automated pre-flight for the classroom delivery package.

Runs only what a program can check (file presence, hashes, media specs, ZIP integrity, references,
handout page count, release state). It CANNOT replace the real classroom test:
    AUTOMATED PREFLIGHT PASS  !=  CLASSROOM HARDWARE TEST PASSED
The real projector / speakers / back-row audibility test must be done by a person using
docs/16-classroom-rehearsal-checklist.md.

Exit 0 if every automated check passes (audio human review pending is reported as a status, not a failure).
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_state  # noqa: E402
import check_final_assets as cfa  # noqa: E402
import release_zip  # noqa: E402
import quality_metrics  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    errors: list[str] = []
    info: dict[str, object] = {}
    release = json.loads((ROOT / "data" / "release.json").read_text(encoding="utf-8"))
    tl = json.loads((ROOT / "data" / "timeline.json").read_text(encoding="utf-8"))
    mp4 = ROOT / "dist" / "vanadium-frontier-animation.mp4"
    wav = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
    srt = ROOT / "dist" / "vanadium-frontier-animation.srt"
    html = ROOT / "index.html"
    pdf = ROOT / "dist" / "handout" / "classroom-handout.pdf"
    refs = ROOT / "tools" / "release_REFERENCES.txt"
    zip_path = ROOT / release["zip_path"]
    version = release["release_version"]
    info["release_version"] = version

    for name, p in (("mp4", mp4), ("wav", wav), ("srt", srt), ("index.html", html), ("handout.pdf", pdf), ("REFERENCES.txt", refs), ("zip", zip_path)):
        if not p.exists():
            errors.append(f"missing {name}: {p}")

    # manifest hash check (dist/SHA256SUMS.txt)
    sums = ROOT / "dist" / "SHA256SUMS.txt"
    if sums.exists():
        table = dict((l.split("  ", 1)[1], l.split("  ", 1)[0]) for l in sums.read_text(encoding="utf-8").strip().splitlines() if "  " in l)
        for rel in ("dist/vanadium-frontier-animation.mp4", "dist/audio/vanadium_voiceover_48k_mono.wav",
                    "dist/vanadium-frontier-animation.srt", "index.html", release["zip_path"]):
            if rel not in table:
                errors.append(f"dist/SHA256SUMS.txt missing {rel}")
            elif sha(ROOT / rel) != table[rel]:
                errors.append(f"SHA-256 mismatch vs dist/SHA256SUMS.txt: {rel}")
        info["manifest_entries"] = len(table)
    else:
        errors.append("missing dist/SHA256SUMS.txt (run tools/check_final_assets.py)")

    # MP4 specs
    if mp4.exists():
        j = cfa.probe(mp4)
        v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
        a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
        if not v or not a:
            errors.append("mp4 missing video or audio stream")
        else:
            if v["codec_name"] != "h264": errors.append(f"video codec {v['codec_name']}")
            if (v["width"], v["height"]) != (1920, 1080): errors.append(f"size {v['width']}x{v['height']}")
            if v["r_frame_rate"] != "30/1": errors.append(f"fps {v['r_frame_rate']}")
            if v["pix_fmt"] != "yuv420p": errors.append(f"pix_fmt {v['pix_fmt']}")
            for key, want in (("color_range", "tv"), ("color_space", "bt709"), ("color_primaries", "bt709"), ("color_transfer", "bt709")):
                if v.get(key) != want: errors.append(f"mp4 {key}={v.get(key)!r} != {want!r}")
            if a["codec_name"] != "aac": errors.append(f"audio codec {a['codec_name']}")
            if a["sample_rate"] != "48000": errors.append(f"audio rate {a['sample_rate']}")
            if a["channels"] != 1: errors.append(f"audio channels {a['channels']}")
            if int(v.get("nb_frames", 0)) != int(tl["total_frames"]): errors.append("mp4 nb_frames != timeline")
            if abs(float(j["format"]["duration"]) - tl["video_sec"]) > 0.05: errors.append("mp4 duration != timeline")
        head = mp4.read_bytes()[:4_000_000]
        if not (0 <= head.find(b"moov") < head.find(b"mdat")):
            errors.append("mp4 faststart check failed")
        info["mp4_sec"] = j["format"]["duration"]

    if wav.exists():
        import wave
        with wave.open(str(wav), "rb") as w:
            if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 48000):
                errors.append("wav format not 48 kHz mono 16-bit")
            if abs(w.getnframes() / w.getframerate() - tl["video_sec"]) > 1 / 30:
                errors.append("wav duration != video")

    if srt.exists():
        cues = re.split(r"\n\s*\n", srt.read_text(encoding="utf-8").strip())
        info["srt_cues"] = len(cues)
        if len(cues) != 13:
            errors.append(f"srt cues {len(cues)} != 13")

    if html.exists():
        src = html.read_text(encoding="utf-8")
        hits = sum(len(re.findall(p, src)) for p, _ in cfa.STATIC_RULES)
        info["html_static_hits"] = hits
        if hits:
            errors.append(f"index.html static hit count {hits}")

    if pdf.exists():
        pages = cfa.pdf_pages(pdf)
        info["handout_pdf_pages"] = pages
        if pages != 1:
            errors.append(f"handout pdf pages {pages} != 1")

    if refs.exists():
        r = refs.read_text(encoding="utf-8")
        if "10.1007/s12209-025-00435-3" not in r or "S-004" in r:
            errors.append("REFERENCES.txt content check failed")

    # zip integrity: shared release_zip contract, in memory (no extractall)
    if zip_path.exists():
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        pron = json.loads((ROOT / "data" / "pronunciation.json").read_text(encoding="utf-8"))
        metrics = quality_metrics.compute_files(ROOT)
        src_map = {
            "README.txt": ROOT / "tools" / "release_readme.txt",
            "vanadium-frontier-animation.mp4": mp4,
            "vanadium-frontier-animation.srt": srt,
            "index.html": html,
            "REFERENCES.txt": refs,
            "CLASSROOM-HANDOUT.pdf": pdf,
            "audio/vanadium_voiceover_48k_mono.wav": wav,
        }
        expected_hashes = {rel: sha(src) for rel, src in src_map.items() if src.exists()}
        zres = release_zip.validate_release_zip(zip_path, release, sources=sources,
                                                expected_hashes=expected_hashes, pron=pron, metrics=metrics)
        info["zip_entries"] = zres["entries"]
        info["zip_crc_ok"] = zres["crc_ok"]
        info["zip_sums_ok"] = zres.get("sums_ok")
        for e in zres["errors"]:
            errors.append(f"zip: {e}")

    # derived state
    d = release_state.derive()
    info["release_status"] = d["derived_release_status"]
    info["audio_overall"] = d["audio_overall"]
    info["color_ok"] = d["color"].get("ok")
    if d["problems"]:
        errors.extend(d["problems"])
    if d["derived_release_status"] != release.get("release_status"):
        errors.append("release.json release_status is stale (run tools/update_release_status.py --apply)")

    audio_map = {
        "ALL_PASS": "ALL PASS" if d["derived_audio_review_status"] == "ALL_VERIFIED" else "ALL PASS (apply pending)",
        "READY_TO_APPLY": "ALL REVIEWED - UNCERTAIN (NOT ALL PASS)",
        "REVIEW_REQUIRED": "REVIEW REQUIRED",
        "DRAFT": "PENDING",
    }
    audio_display = audio_map.get(d["audio_overall"], d["audio_overall"])
    hw_raw = str(release.get("classroom_hardware_test_status", "PENDING"))
    hw_record = release.get("classroom_hardware_test_record", "")
    if hw_raw == "passed" and hw_record and (ROOT / hw_record).exists():
        hw_display = "PASSED"
    else:
        hw_display = "PENDING"
    rate_warn = "PRESENT" if any(w.startswith("W1:") for w in d["warnings"]) else "NONE"
    info["audio_overall"] = d["audio_overall"]
    info["release_status"] = d["derived_release_status"]

    print("PASS" if not errors else "FAIL")
    for k, v in info.items():
        print(f"{k}={v}")
    for e in errors:
        print("ERROR", e)
    print()
    print("AUTOMATED PREFLIGHT:", "PASS" if not errors else "FAIL")
    print(f"RELEASE PACKAGE: {version}")
    print(f"AUDIO HUMAN REVIEW: {audio_display}")
    print(f"CLASSROOM HARDWARE TEST: {hw_display}")
    print(f"ORIGINAL SPEECH RATE WARNING: {rate_warn}")
    if audio_display == "PENDING":
        print("  -> 14 个口播术语尚未经人工听检（见 docs/20-human-acceptance-runbook.md）")
    if hw_display == "PENDING":
        print("  -> 自动预检通过 ≠ 真实教室投影/音响测试通过；请按 docs/16-classroom-rehearsal-checklist.md 现场检查")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
