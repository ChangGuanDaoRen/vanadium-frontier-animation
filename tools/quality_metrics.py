#!/usr/bin/env python3
"""quality_metrics.py (M11) — single source of computed quality metrics.

All numbers used in QUALITY-NOTES.txt, release state checks and reports come from here, computed from
the JSON data (and human review results if present) instead of hardcoded strings.

Two different rate metrics are always kept apart:
  * original speech rate  = CJK chars / speech duration (no pauses)   -> the TTS pronunciation speed
  * presentation rate     = CJK chars / (speech + pauses)            -> classroom pacing incl. pauses
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEECH_RATE_CAP = 4.5  # classroom standard hard cap (docs/03-classroom-standards.md)


def _load(p):
    if isinstance(p, (str, Path)):
        return json.loads(Path(p).read_text(encoding="utf-8"))
    return p


def _cjk(s: str) -> int:
    return sum(1 for ch in s if "\u4e00" <= ch <= "\u9fff")


def compute(script, timeline, pacing, pron, results=None, char_counts=None) -> dict:
    script, timeline, pacing, pron = _load(script), _load(timeline), _load(pacing), _load(pron)
    tl_by_id = {e["line_id"]: e for e in timeline["lines"]}
    rows = []
    total_chars = 0
    speech = 0.0
    for line in script["lines"]:
        lid = line["line_id"]
        chars = line.get("char_count")
        if not isinstance(chars, int):
            chars = _cjk(line["tts_text"])
        dur = float(tl_by_id[lid]["duration_sec"])
        cps = chars / dur
        rows.append({"line_id": lid, "chars": chars, "duration_sec": dur, "chars_per_sec": round(cps, 2),
                     "gap_after_sec": float(tl_by_id[lid].get("gap_after_sec", 0.0))})
        total_chars += chars
        speech += dur
    gaps = sum(r["gap_after_sec"] for r in rows)
    over = [r["line_id"] for r in rows if r["chars_per_sec"] > SPEECH_RATE_CAP]
    fastest = max(rows, key=lambda r: r["chars_per_sec"])
    slowest = min(rows, key=lambda r: r["chars_per_sec"])
    spoken = [t for t in pron if t.get("spoken_in_audio")]
    display = [t for t in pron if t.get("spoken_in_audio") is False]
    status = {}
    for t in spoken:
        status[t["tts_verification_status"]] = status.get(t["tts_verification_status"], 0) + 1
    res_issue = None
    if isinstance(results, dict):
        res_issue = sum(1 for l in results.get("lines", []) if isinstance(l, dict) and l.get("verdict") == "issue")
    return {
        "total_chars": total_chars,
        "speech_total_sec": round(speech, 4),
        "gaps_total_sec": round(gaps, 4),
        "avg_speech_rate": round(total_chars / speech, 2) if speech else None,
        "presentation_rate": round(total_chars / (speech + gaps), 2) if (speech + gaps) else None,
        "speech_rate_cap": SPEECH_RATE_CAP,
        "lines_over_cap": over,
        "lines_over_cap_detail": [{"line_id": r["line_id"], "chars_per_sec": r["chars_per_sec"]} for r in rows if r["line_id"] in over],
        "fastest_line": {"line_id": fastest["line_id"], "chars_per_sec": fastest["chars_per_sec"]},
        "slowest_line": {"line_id": slowest["line_id"], "chars_per_sec": slowest["chars_per_sec"]},
        "lines": rows,
        "total_frames": timeline["total_frames"],
        "video_sec": timeline["video_sec"],
        "head_sec": pacing.get("head_sec"),
        "tail_sec": pacing.get("tail_sec"),
        "spoken_term_count": len(spoken),
        "display_only_term_count": len(display),
        "term_status_counts": status,
        "terms_pending": status.get("pending_audio_test", 0),
        "terms_verified": status.get("verified_in_audio", 0),
        "terms_failed": status.get("failed_audio_review", 0),
        "results_present": isinstance(results, dict),
        "results_line_issues": res_issue,
    }


def compute_files(root: Path | None = None, results_path: Path | None = None) -> dict:
    root = Path(root or ROOT)
    results = None
    rp = results_path or (root / "reports" / "audio-review-results.json")
    if Path(rp).exists():
        try:
            results = json.loads(Path(rp).read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            results = None
    return compute(root / "data" / "script.json", root / "data" / "timeline.json",
                   root / "data" / "pacing.json", root / "data" / "pronunciation.json", results)


if __name__ == "__main__":
    m = compute_files()
    print(json.dumps({k: m[k] for k in ("total_chars", "speech_total_sec", "gaps_total_sec", "avg_speech_rate",
                                        "presentation_rate", "lines_over_cap", "lines_over_cap_detail",
                                        "fastest_line", "slowest_line", "total_frames", "video_sec",
                                        "spoken_term_count", "term_status_counts")}, ensure_ascii=False, indent=2))
