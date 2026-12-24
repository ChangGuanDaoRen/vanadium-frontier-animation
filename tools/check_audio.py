#!/usr/bin/env python3
"""check_audio.py (M10): verify audio assets, pacing, and human audio review status.

Static/objective checks (never proof of pronunciation):
  - 13 raw MP3 (44.1 kHz mono), 13 selected MP3 == raw, hashes match docs/09-m4-audio-log.md
  - 13 per-line 48 kHz mono WAV, durations match timeline & audio log
  - master WAV 48 kHz mono, duration == timeline.video_sec
  - data/pacing.json valid
  - data/audio-review-manifest.json valid and hashes match current line WAVs

Human review status (data/pronunciation.json + reports/audio-review-results.json):
  allowed pairs per spoken term:
    (pending_audio_test, human_review_required)     -> pending
    (verified_in_audio, human_reviewed_pass)        -> must have valid complete review evidence
    (failed_audio_review, human_reviewed_issue)     -> must have valid evidence with an issue
  display-only terms: (not_spoken, not_applicable_display_only) and must not be in review results

Exit codes:
  0 = assets PASS and no failed terms (pending review is reported as WARNING / REVIEW PENDING)
  1 = FAIL (asset problem, invalid status, verified without valid evidence, or review issue found -> REVIEW REQUIRED)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_review_lib as lib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "temp" / "m4" / "raw"
SEL = ROOT / "temp" / "m4" / "selected"
LINES = ROOT / "dist" / "audio" / "lines"
MASTER = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
LOG = ROOT / "docs" / "09-m4-audio-log.md"
SCRIPT = ROOT / "data" / "script.json"
PACING = ROOT / "data" / "pacing.json"
PRON = ROOT / "data" / "pronunciation.json"
TIMELINE = ROOT / "data" / "timeline.json"
GUIDE = ROOT / "docs" / "12-audio-listening-guide.md"
MANIFEST = ROOT / "data" / "audio-review-manifest.json"
RESULTS = ROOT / "reports" / "audio-review-results.json"

ALLOWED_PAIRS = {
    ("pending_audio_test", "human_review_required"),
    ("verified_in_audio", "human_reviewed_pass"),
    ("failed_audio_review", "human_reviewed_issue"),
}
DISPLAY_PAIR = ("not_spoken", "not_applicable_display_only")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate", "-show_entries",
         "stream=codec_name,sample_rate,channels,bit_rate", "-of", "json", str(path)],
        capture_output=True, text=True).stdout
    return json.loads(out)


def audit_review(pron: list[dict], manifest: dict, results, current_hashes: dict[str, str]) -> dict:
    """Audit pronunciation review status against manifest and results. Pure function (unit-testable)."""
    errors: list[str] = []
    warnings: list[str] = []
    info = {"verified": [], "pending": [], "issue": [], "display_only": [], "results_valid": None}

    # manifest freshness
    for l in manifest.get("lines", []):
        cur = current_hashes.get(l["line_id"])
        if cur != l["sha256"]:
            errors.append(f"manifest sha256 for {l['line_id']} does not match current audio file (stale manifest)")

    man_terms = {t["term_id"]: t for t in manifest.get("terms", [])}
    man_display = {t["term_id"] for t in manifest.get("display_only_terms", [])}

    results_ok = False
    results_complete = False
    res_errors: list[str] = []
    if results is None:
        res_errors = ["no audio-review-results.json (human listening not done)"]
    else:
        res_errors, summary = lib.validate_results(results, manifest, current_hashes=current_hashes, require_complete=True)
        results_ok = not res_errors
        results_complete = results_ok
    info["results_valid"] = results_ok
    if results is not None and not results_ok:
        warnings.append("audio-review-results.json present but incomplete/invalid: " + "; ".join(res_errors[:3]))

    states = lib.term_review_state(results, manifest) if isinstance(results, dict) else {}

    for t in pron:
        tid = t.get("term_id")
        pair = (t.get("tts_verification_status"), t.get("audio_review_status"))
        spoken = t.get("spoken_in_audio")
        if spoken is False or tid in man_display:
            info["display_only"].append(tid)
            if pair != DISPLAY_PAIR:
                errors.append(f"{tid}: display-only term must be {DISPLAY_PAIR}, got {pair}")
            if isinstance(results, dict):
                for rt in results.get("terms", []) or []:
                    if isinstance(rt, dict) and rt.get("term_id") == tid:
                        errors.append(f"{tid}: display-only term must not appear in audio review results")
            continue
        if tid not in man_terms:
            errors.append(f"{tid}: spoken term missing from audio-review manifest")
            continue
        if pair not in ALLOWED_PAIRS:
            errors.append(f"{tid}: invalid status pair {pair}")
            continue
        st = states.get(tid, {"state": "pending", "occurrences": []})
        if pair == ("pending_audio_test", "human_review_required"):
            info["pending"].append(tid)
            if st.get("state") == "pass" and results_complete:
                warnings.append(f"{tid}: review results show pass but pronunciation.json is still pending (run tools/apply_audio_review.py --apply)")
            continue
        if pair == ("verified_in_audio", "human_reviewed_pass"):
            if not results_ok:
                errors.append(f"{tid}: verified_in_audio but review results missing/invalid")
                continue
            if st.get("state") != "pass":
                errors.append(f"{tid}: verified_in_audio but review results state is {st.get('state')!r}")
                continue
            ev = t.get("audio_review")
            if not isinstance(ev, dict) or ev.get("result") != "pass" or lib.parse_iso(ev.get("reviewed_at")) is None:
                errors.append(f"{tid}: verified_in_audio missing valid audio_review evidence block")
                continue
            ev_occ = {(o.get("line_id"), o.get("sha256"), o.get("verdict")) for o in ev.get("occurrences", []) if isinstance(o, dict)}
            want_occ = {(o["line_id"], current_hashes.get(o["line_id"]), "pass") for o in man_terms[tid]["occurrences"]}
            if ev_occ != want_occ:
                errors.append(f"{tid}: audio_review occurrences do not match manifest/current audio hashes")
                continue
            info["verified"].append(tid)
        if pair == ("failed_audio_review", "human_reviewed_issue"):
            if not results_ok:
                errors.append(f"{tid}: failed_audio_review but no valid review record")
                continue
            if st.get("state") != "issue":
                errors.append(f"{tid}: failed_audio_review but results show state {st.get('state')!r}")
                continue
            ev = t.get("audio_review")
            if not isinstance(ev, dict) or ev.get("result") != "issue":
                errors.append(f"{tid}: failed_audio_review missing audio_review evidence block")
                continue
            info["issue"].append(tid)

    for tid in man_terms:
        if tid not in {t.get("term_id") for t in pron}:
            errors.append(f"{tid}: manifest spoken term missing from pronunciation.json")

    n_spoken = len([t for t in pron if t.get("spoken_in_audio")])
    if info["issue"]:
        state = "REVIEW REQUIRED"
    elif n_spoken and len(info["verified"]) == n_spoken:
        state = "ALL VERIFIED"
    else:
        state = "PENDING"
    info["state"] = state
    info["errors"] = errors
    info["warnings"] = warnings
    info["counts"] = {"spoken": n_spoken, "verified": len(info["verified"]), "issue": len(info["issue"]), "pending": len(info["pending"]), "display_only": len(info["display_only"])}
    return info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pron", default=str(PRON))
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--results", default=str(RESULTS))
    ap.add_argument("--lines-dir", default=str(LINES))
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args()
    root = Path(args.root)
    lines_dir = Path(args.lines_dir)
    results_path = Path(args.results)

    errors: list[str] = []
    warnings: list[str] = []
    manifest_path = Path(args.manifest)
    pron = lib.load_json(Path(args.pron))
    tl = lib.load_json(SCRIPT.parent / "timeline.json") if (SCRIPT.parent / "timeline.json").exists() else lib.load_json(root / "data" / "timeline.json")
    pacing = lib.load_json(PACING)
    script = lib.load_json(SCRIPT)
    lines = [f"L{i:02d}" for i in range(1, 14)]
    log_text = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    if not LOG.exists():
        errors.append("docs/09-m4-audio-log.md missing")
    if not GUIDE.exists():
        errors.append("docs/12-audio-listening-guide.md missing")

    stats = {"raw_mp3": 0, "selected_mp3": 0, "line_wav": 0, "hash_in_log": 0, "hash_missing": 0,
             "format_errors": 0, "duration_mismatch": 0, "selected_mismatch": 0}
    log_dur = {}
    for m in re.finditer(r"^\|\s*(L\d\d)\s*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([\d.]+)\s*\|", log_text, re.M):
        log_dur[m.group(1)] = float(m.group(2))

    for lid in lines:
        raw = RAW / f"{lid}_a.mp3"; sel = SEL / f"{lid}.mp3"; wav = lines_dir / f"{lid}_48k.wav"
        if not raw.exists():
            errors.append(f"missing raw {raw}")
        else:
            stats["raw_mp3"] += 1
            j = probe(raw); st = j["streams"][0]
            if st["codec_name"] != "mp3" or int(st["sample_rate"]) != 44100 or st["channels"] != 1:
                stats["format_errors"] += 1; errors.append(f"{lid} raw format unexpected: {st}")
            if sha(raw) in log_text:
                stats["hash_in_log"] += 1
            else:
                stats["hash_missing"] += 1; errors.append(f"{lid} sha256 not found in audio log")
        if not sel.exists():
            errors.append(f"missing selected {sel}")
        else:
            stats["selected_mp3"] += 1
            if raw.exists() and sha(sel) != sha(raw):
                stats["selected_mismatch"] += 1; errors.append(f"{lid} selected mp3 differs from raw take")
        if not wav.exists():
            errors.append(f"missing line wav {wav}"); continue
        stats["line_wav"] += 1
        with wave.open(str(wav), "rb") as w:
            nch, sw, fr, nfr = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        if (nch, sw, fr) != (1, 2, 48000):
            stats["format_errors"] += 1; errors.append(f"{lid} wav format unexpected: ch={nch} width={sw} rate={fr}")
        dur = nfr / fr
        e = next((x for x in tl["lines"] if x["line_id"] == lid), None)
        if e is None or abs(e["duration_sec"] - dur) > 0.002:
            stats["duration_mismatch"] += 1; errors.append(f"{lid} timeline duration != wav {dur:.4f}")
        if lid in log_dur and abs(log_dur[lid] - dur) > 0.002:
            stats["duration_mismatch"] += 1; errors.append(f"{lid} audio log duration != wav {dur:.4f}")

    master_ok = MASTER.exists(); master_sec = None
    if not master_ok:
        errors.append(f"missing master {MASTER}")
    else:
        with wave.open(str(MASTER), "rb") as w:
            nch, sw, fr, nfr = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        master_sec = nfr / fr
        if (nch, sw, fr) != (1, 2, 48000):
            errors.append(f"master format unexpected: ch={nch} width={sw} rate={fr}")
        if abs(master_sec - tl["video_sec"]) > 1 / 30 + 1e-6:
            errors.append(f"master duration {master_sec} != video_sec {tl['video_sec']}")

    gaps = {g["line_id"]: float(g["gap_after_sec"]) for g in pacing.get("gaps", [])}
    if pacing.get("script_version") != script.get("script_version"):
        errors.append("pacing script_version != script.json")
    if set(gaps) != set(lines[:-1]):
        errors.append(f"pacing gaps must cover L01..L12 exactly, got {sorted(gaps)}")
    if abs(sum(gaps.values()) - float(pacing.get("total_gap_sec", -1))) > 1e-6:
        errors.append("pacing total_gap_sec != sum of gaps")
    if any(v < 0.15 or v > 1.5 for v in gaps.values()):
        errors.append("pacing gap outside 0.15-1.5 s")

    # manifest + review audit
    rev = None
    if not manifest_path.exists():
        errors.append(f"missing audio-review manifest {manifest_path} (run tools/build_review_manifest.py)")
    else:
        manifest = lib.load_json(manifest_path)
        cur_hashes = lib.line_hashes(manifest, root)
        results = lib.load_json(results_path) if results_path.exists() else None
        rev = audit_review(pron, manifest, results, cur_hashes)
        errors.extend(rev["errors"])
        warnings.extend(rev["warnings"])

    # exit determination
    blocking = list(errors) + (["AUDIO REVIEW: REVIEW REQUIRED (" + ", ".join(rev["issue"]) + ")"] if rev and rev["issue"] else [])
    ok = not blocking
    print("PASS" if ok else "FAIL")
    print(f"lines={len(lines)}")
    print(f"raw_mp3={stats['raw_mp3']} selected_mp3={stats['selected_mp3']} line_wav={stats['line_wav']} hash_in_log={stats['hash_in_log']}")
    print(f"format_errors={stats['format_errors']} duration_mismatch={stats['duration_mismatch']} selected_mismatch={stats['selected_mismatch']} hash_missing={stats['hash_missing']}")
    print(f"master={'present' if master_ok else 'missing'} master_sec={master_sec}")
    print(f"pacing_version={pacing.get('pacing_version')} gaps_total={sum(gaps.values()):.2f}s head={pacing.get('head_sec')} tail={pacing.get('tail_sec')}")
    if rev:
        c = rev["counts"]
        print(f"pronunciation spoken={c['spoken']} verified={c['verified']} issue={c['issue']} pending={c['pending']} display_only={c['display_only']}")
        print(f"AUDIO_REVIEW={rev['state']} results_valid={rev['results_valid']}")
        for w in rev["warnings"]:
            print("WARNING", w)
        if rev["state"] == "PENDING":
            print("WARNING audio human review is still PENDING (objective file checks only; pronunciation NOT verified by a human)")
        elif rev["state"] == "REVIEW REQUIRED":
            print("REVIEW REQUIRED: human listening found pronunciation issue(s): " + ", ".join(rev["issue"]))
    for e in blocking:
        print("ERROR", e)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
