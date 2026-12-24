#!/usr/bin/env python3
"""check_release_state.py (M11) — verify data/release.json matches the real derived state.

Checks:
  - release_status / audio_review_status match the derived state (PENDING / REVIEW_REQUIRED / ...)
  - warnings list matches the derived list (speech rate, human review, colour metadata, classroom test)
  - zip_path / zip_name / zip_root match release_version and the zip exists
  - previous releases exist and their recorded SHA-256 is unchanged
  - media flags are coherent (container-only metadata change vs encoded stream change)
Exit 0 PASS, 1 FAIL. Prints a clear state summary (includes AUDIO HUMAN REVIEW PENDING when applicable).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_state  # noqa: E402


def main() -> int:
    d = release_state.derive()
    errors = list(d["problems"])
    if d["declared_release_status"] != d["derived_release_status"]:
        errors.append(f"release_status declared {d['declared_release_status']!r} != derived {d['derived_release_status']!r}")
    if d["declared_audio_review_status"] != d["derived_audio_review_status"]:
        errors.append(f"audio_review_status declared {d['declared_audio_review_status']!r} != derived {d['derived_audio_review_status']!r}")
    if list(d["declared_warnings"]) != list(d["warnings"]):
        errors.append("warnings list in release.json is stale (run tools/update_release_status.py --apply)")
    ok = not errors
    print("PASS" if ok else "FAIL")
    print(f"release_version={d['release_version']} zip={d['zip_path']}")
    print(f"release_status={d['derived_release_status']} audio_review_status={d['derived_audio_review_status']}")
    print(f"LINE_AUDIO_REVIEW={d['line_state']} TERM_PRONUNCIATION_REVIEW={d['term_state']} OVERALL_AUDIO_REVIEW={d['audio_overall']}")
    print(f"avg_speech_rate={d['metrics']['avg_speech_rate']} presentation_rate={d['metrics']['presentation_rate']} lines_over_cap={d['metrics']['lines_over_cap']}")
    print(f"color={ {k: d['color'].get(k) for k in ('color_range','color_space','color_primaries','color_transfer')} } ok={d['color'].get('ok')}")
    print(f"warnings={len(d['warnings'])}")
    for w in d["warnings"]:
        print("WARNING", w)
    if d["audio_overall"] == "PENDING":
        print("AUDIO HUMAN REVIEW PENDING (14 spoken terms not yet human-reviewed)")
    elif d["audio_overall"] == "REVIEW_REQUIRED":
        print("REVIEW REQUIRED: human review found issue(s) or stale evidence")
    for e in errors:
        print("ERROR", e)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
