#!/usr/bin/env python3
"""release_state.py (M11) — derive the real release/audio-review state from data and check release.json.

Pure stdlib. Used by:
  - tools/update_release_status.py (--apply writes derived state into data/release.json)
  - tools/check_release_state.py   (read-only consistency check)
  - tools/check_final_assets.py / tools/classroom_preflight.py (optional reuse)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_review_lib as lib  # noqa: E402
import quality_metrics  # noqa: E402
import check_audio  # noqa: E402
import release_zip  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def mp4_color(root: Path) -> dict:
    mp4 = root / "dist" / "vanadium-frontier-animation.mp4"
    if not mp4.exists():
        return {"present": False}
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=color_range,color_space,color_primaries,color_transfer",
                              "-of", "json", str(mp4)], capture_output=True, text=True).stdout
        st = json.loads(out)["streams"][0]
    except Exception:  # noqa: BLE001
        return {"present": True, "error": "ffprobe failed"}
    ok = st.get("color_range") == "tv" and st.get("color_space") == "bt709" \
        and st.get("color_primaries") == "bt709" and st.get("color_transfer") == "bt709"
    return {"present": True, "ok": ok, **st}


def derive(root: Path | None = None) -> dict:
    root = Path(root or ROOT)
    release = lib.load_json(root / "data" / "release.json")
    pron = lib.load_json(root / "data" / "pronunciation.json")
    manifest = lib.load_json(root / "data" / "audio-review-manifest.json")
    results = None
    rp = root / "reports" / "audio-review-results.json"
    if rp.exists():
        try:
            results = lib.load_json(rp)
        except Exception:  # noqa: BLE001
            results = None
    hashes = lib.line_hashes(manifest, root)
    rev = check_audio.audit_review(pron, manifest, results, hashes)
    metrics = quality_metrics.compute_files(root)
    color = mp4_color(root)

    warnings = []
    if metrics["lines_over_cap"] or (metrics["avg_speech_rate"] or 0) > metrics["speech_rate_cap"]:
        warnings.append(
            f"W1: original narration speech rate {metrics['avg_speech_rate']:.2f} chars/s overall; "
            f"{', '.join(metrics['lines_over_cap'])} ({min(d['chars_per_sec'] for d in metrics['lines_over_cap_detail']):.2f}-"
            f"{max(d['chars_per_sec'] for d in metrics['lines_over_cap_detail']):.2f} chars/s) exceed the "
            f"{metrics['speech_rate_cap']} chars/s classroom cap; M9 pauses ({metrics['gaps_total_sec']} s) only improve "
            f"overall presentation pace to {metrics['presentation_rate']:.2f} chars/s and do not change speech rate"
        ) if metrics["lines_over_cap"] else []
    if rev["state"] == "DRAFT":
        warnings.append(
            f"W2: human audio review pending ({rev['counts']['pending']}/{rev['counts']['spoken']} spoken terms still pending_audio_test / "
            "human_review_required until a person listens via tools/audio-review.html and runs apply_audio_review.py --apply)"
        )
    elif rev["state"] == "READY_TO_APPLY":
        warnings.append("W2: human audio review is complete but contains UNCERTAIN verdicts — not all terms verified (uncertain is NOT pass; see check_audio.py)")
    elif rev["state"] == "REVIEW_REQUIRED":
        warnings.append("W2: human audio review found audio issue(s) or stale evidence — REVIEW REQUIRED (see check_audio.py)")
    elif rev["state"] == "ALL_PASS" and rev["term_state"] != "ALL_PASS":
        warnings.append("W2: review results show ALL_PASS but data/pronunciation.json is not yet synchronized "
                        "(run tools/apply_audio_review.py --apply)")
    if not color.get("ok"):
        warnings.append("W6: MP4 color metadata incomplete (color_range=tv / color_space=bt709 / color_primaries=bt709 / color_transfer=bt709 required)")
    hw_status = str(release.get("classroom_hardware_test_status", "PENDING"))
    hw_record = release.get("classroom_hardware_test_record", "")
    hw_passed = hw_status == "passed" and bool(hw_record) and (root / hw_record).exists()
    if not hw_passed:
        warnings.append("W7: classroom hardware test pending (real projector / speakers / back-row audibility must be checked by the user with docs/16-classroom-rehearsal-checklist.md; a passed status also needs the recorded classroom_hardware_test_record file)")

    if rev["state"] == "REVIEW_REQUIRED":
        release_status = "REVIEW_REQUIRED"
    elif warnings:
        release_status = "COMPLETE_WITH_WARNINGS"
    else:
        release_status = "COMPLETE"

    audio_status = "REVIEW_REQUIRED" if rev["state"] == "REVIEW_REQUIRED" else ("ALL_VERIFIED" if rev["state"] == "ALL_PASS" and rev["term_state"] == "ALL_PASS" else "PENDING")

    # structural checks of release.json paths / previous releases
    problems = []
    ver = release.get("release_version", "")
    zip_path = root / release.get("zip_path", "")
    if not zip_path.exists():
        problems.append(f"current release zip missing: {release.get('zip_path')}")
    if release.get("zip_name") and ver and ver not in release["zip_name"]:
        problems.append("zip_name does not contain release_version")
    if release.get("zip_root") and ver and ver not in release["zip_root"]:
        problems.append("zip_root does not contain release_version")
    for prev in release.get("previous_releases", []):
        p = root / prev.get("zip_path", "")
        if not p.exists():
            problems.append(f"previous release zip missing: {prev.get('zip_path')}")
        elif prev.get("zip_sha256") and _sha(p) != prev["zip_sha256"]:
            problems.append(f"previous release zip hash changed: {prev.get('zip_path')}")
        if prev.get("release_version") == ver:
            problems.append(f"previous_releases must not duplicate current version {ver}")
    # media flags sanity
    if release.get("encoded_streams_changed") and release.get("media_content_changed"):
        problems.append("media_content_changed and encoded_streams_changed both true — clarify flags")
    if release.get("media_container_metadata_changed") and release.get("encoded_streams_changed"):
        problems.append("container metadata change should not also claim encoded_streams_changed")

    return {
        "release_version": ver, "zip_path": release.get("zip_path"),
        "derived_release_status": release_status,
        "declared_release_status": release.get("release_status"),
        "derived_audio_review_status": audio_status,
        "declared_audio_review_status": release.get("audio_review_status"),
        "audio_overall": rev["state"], "line_state": rev["line_state"], "term_state": rev["term_state"],
        "warnings": warnings,
        "declared_warnings": release.get("warnings", []),
        "metrics": metrics, "color": color, "review": rev,
        "problems": problems,
    }


def write_release_json(path: Path, release: dict) -> None:
    """Atomic, validated write of data/release.json (unique temp + fsync + os.replace)."""
    required = ("release_version", "zip_name", "zip_path", "release_status", "audio_review_status", "warnings")
    missing = [k for k in required if k not in release]
    if missing:
        raise ValueError(f"release.json candidate missing keys: {missing}")
    if not isinstance(release["warnings"], list) or not all(isinstance(w, str) for w in release["warnings"]):
        raise ValueError("release.json warnings must be a list of strings")
    text = json.dumps(release, ensure_ascii=False, indent=2) + "\n"
    parsed = json.loads(text)
    if parsed.get("release_version") != release.get("release_version"):
        raise ValueError("release.json round-trip mismatch")
    release_zip.atomic_write_text(Path(path), text)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    root = ROOT
    d = derive(root)
    rel_path = root / "data" / "release.json"
    release = lib.load_json(rel_path)
    changed = []
    for key, val in (("release_status", d["derived_release_status"]),
                     ("audio_review_status", d["derived_audio_review_status"]),
                     ("warnings", d["warnings"])):
        if release.get(key) != val:
            changed.append(key)
            release[key] = val
    release.setdefault("classroom_hardware_test_status", "PENDING")
    print("mode:", "APPLY" if args.apply else "DRY-RUN (use --apply to write)")
    print(f"release_version={d['release_version']}")
    print(f"release_status: declared={d['declared_release_status']} derived={d['derived_release_status']}")
    print(f"audio_review_status: declared={d['declared_audio_review_status']} derived={d['derived_audio_review_status']} overall={d['audio_overall']}")
    print(f"line={d['line_state']} term={d['term_state']}")
    for name, m in (("avg_speech_rate", d["metrics"]["avg_speech_rate"]), ("presentation_rate", d["metrics"]["presentation_rate"]),
                    ("lines_over_cap", d["metrics"]["lines_over_cap"]), ("gaps_total_sec", d["metrics"]["gaps_total_sec"])):
        print(f"  {name}={m}")
    even = "\n  "
    print(f"warnings ({len(d['warnings'])}):{even}" + even.join(d["warnings"]))
    for w in d["problems"]:
        print("PROBLEM", w)
    if args.apply:
        if d["problems"]:
            print("NOT WRITTEN: release state has structural problems; release.json left untouched")
            return 1
        try:
            write_release_json(rel_path, release)
            print("applied; changed fields:", changed or "(none)")
        except (OSError, ValueError) as e:
            print("WRITE FAILED; release.json left untouched:", e)
            return 1
    return 0 if not d["problems"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
