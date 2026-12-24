#!/usr/bin/env python3
"""check_audio.py (M11): audio assets, pacing, and the two-dimension human audio review state.

Two dimensions are reported separately:
  LINE_AUDIO_REVIEW          per-line overall audio quality (13 lines: complete / truncated / noise / artifact ...)
  TERM_PRONUNCIATION_REVIEW  per-term pronunciation at every spoken occurrence (14 terms / 17 positions)
  OVERALL_AUDIO_REVIEW       DRAFT | READY_TO_APPLY | ALL_PASS | REVIEW_REQUIRED
                             (same vocabulary as tools/audio_review_lib.overall_state and tools/audio-review.html)

Rules:
  - a real `issue` in the human results is REPORTED IMMEDIATELY as REVIEW_REQUIRED, even if
    tools/apply_audio_review.py has not yet been run (with an explicit note);
  - no/incomplete real review -> DRAFT (WARNING, exit 0);
  - complete review with some uncertain (no issue) -> READY_TO_APPLY (WARNING, exit 0; uncertain is NOT pass);
  - verified_in_audio requires a complete, valid results document + audio_review evidence matching
    current WAV hashes; failed_audio_review requires equally strict evidence of an issue;
  - display-only terms must stay not_spoken / not_applicable_display_only and must not appear in results.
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

ALLOWED_PAIRS = lib.ALLOWED_STATUS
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
    """Audit pronunciation review status + human results. Pure function (unit-testable)."""
    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []
    info = {"verified": [], "pending": [], "issue": [], "display_only": []}

    # manifest freshness
    for l in manifest.get("lines", []):
        if current_hashes.get(l["line_id"]) != l["sha256"]:
            errors.append(f"manifest sha256 for {l['line_id']} does not match current audio file (stale manifest)")
    man_terms = {t["term_id"]: t for t in manifest.get("terms", [])}
    man_display = {t["term_id"] for t in manifest.get("display_only_terms", [])}

    # ---- results validation (partial vs complete) ----
    res_summary = None
    results_partial_ok = False
    results_complete = False
    res_errors: list[str] = []
    stale_audio = False
    if results is None:
        res_errors = ["no audio-review-results.json (human listening not done)"]
    else:
        res_errors, res_summary = lib.validate_results(results, manifest, current_hashes=current_hashes, require_complete=False)
        stale_audio = any("sha256" in e for e in res_errors)
        results_partial_ok = not res_errors
        if results_partial_ok:
            comp_errors, _ = lib.validate_results(results, manifest, current_hashes=current_hashes, require_complete=True)
            results_complete = not comp_errors
        if not results_partial_ok:
            warnings.append("audio-review-results.json present but invalid/incomplete: " + "; ".join(res_errors[:3]))

    # ---- dimension 1: line audio quality ----
    line_states = lib.line_review_state(results, manifest) if isinstance(results, dict) else {l["line_id"]: {"verdict": "pending", "has_issue": False, "sha_matches": None} for l in manifest["lines"]}
    line_counts = {"pass": 0, "issue": 0, "uncertain": 0, "pending": 0}
    for lid, st in line_states.items():
        v = st.get("verdict", "pending")
        line_counts[v] = line_counts.get(v, 0) + 1
    line_issue = line_counts.get("issue", 0) > 0
    line_pending = line_counts.get("pending", 0) > 0 or len(line_states) < len(manifest["lines"])
    line_uncertain = line_counts.get("uncertain", 0) > 0
    if line_issue:
        line_state = "REVIEW_REQUIRED"
    elif line_pending:
        line_state = "DRAFT"
    elif line_uncertain:
        line_state = "READY_TO_APPLY"
    else:
        line_state = "ALL_PASS"

    # ---- dimension 2: term pronunciation (pronunciation.json + results) ----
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
            if not results_complete:
                errors.append(f"{tid}: verified_in_audio but review results missing/incomplete/invalid")
                continue
            if st.get("state") != "pass":
                errors.append(f"{tid}: verified_in_audio but review results state is {st.get('state')!r}")
                continue
            ev = t.get("audio_review")
            if not isinstance(ev, dict) or ev.get("result") != "pass" or lib.parse_iso(ev.get("reviewed_at")) is None:
                errors.append(f"{tid}: verified_in_audio missing valid audio_review evidence block")
                continue
            want = {(o["line_id"], o["phrase"], current_hashes.get(o["line_id"]), "pass") for o in man_terms[tid]["occurrences"]}
            got = {(o.get("line_id"), o.get("phrase"), o.get("sha256"), o.get("verdict")) for o in ev.get("occurrences", []) if isinstance(o, dict)}
            if got != want:
                errors.append(f"{tid}: audio_review occurrences do not match manifest/current audio hashes")
                continue
            info["verified"].append(tid)
            continue
        if pair == ("failed_audio_review", "human_reviewed_issue"):
            if not results_complete:
                errors.append(f"{tid}: failed_audio_review but no complete/valid review record")
                continue
            if st.get("state") != "issue":
                errors.append(f"{tid}: failed_audio_review but results show state {st.get('state')!r}")
                continue
            ev = t.get("audio_review")
            if not isinstance(ev, dict) or ev.get("result") != "issue" or lib.parse_iso(ev.get("reviewed_at")) is None:
                errors.append(f"{tid}: failed_audio_review missing valid audio_review evidence block")
                continue
            # strict: evidence must cover all manifest occurrences with phrase + current hash + verdict from results
            res_map = {(o["line_id"], o["phrase"]): (o["verdict"], current_hashes.get(o["line_id"])) for o in st.get("occurrences", [])}
            ev_occ = [(o.get("line_id"), o.get("phrase"), o.get("sha256"), o.get("verdict")) for o in ev.get("occurrences", []) if isinstance(o, dict)]
            if len(ev_occ) != len(man_terms[tid]["occurrences"]):
                errors.append(f"{tid}: failed_audio_review evidence occurrences incomplete")
                continue
            ok = True
            for o in man_terms[tid]["occurrences"]:
                key = (o["line_id"], o["phrase"])
                if key not in res_map:
                    ok = False; break
                verdict, h = res_map[key]
                if not any(e[:2] == key and e[2] == h and e[3] == verdict for e in ev_occ):
                    ok = False; break
            if not ok or len({(e[0], e[1]) for e in ev_occ}) != len(ev_occ):
                errors.append(f"{tid}: failed_audio_review evidence does not match results/current hashes")
                continue
            info["issue"].append(tid)

    for tid in man_terms:
        if tid not in {t.get("term_id") for t in pron}:
            errors.append(f"{tid}: manifest spoken term missing from pronunciation.json")

    n_spoken = len([t for t in pron if t.get("spoken_in_audio")])
    if info["issue"]:
        term_state = "REVIEW_REQUIRED"
    elif n_spoken and len(info["verified"]) == n_spoken:
        term_state = "ALL_PASS"
    elif (results_partial_ok and res_summary and res_summary.get("global_confirmed")
          and res_summary.get("all_reviewed") and not res_summary.get("has_issue")
          and res_summary.get("has_uncertain")):
        term_state = "READY_TO_APPLY"
    else:
        term_state = "DRAFT"

    # ---- overall state: unify with lib.overall_state / browser page ----
    results_has_issue = bool(isinstance(results, dict) and res_summary and res_summary.get("has_issue"))
    results_state = None
    if results_partial_ok and res_summary is not None:
        results_state = lib.overall_state(res_summary)  # DRAFT | REVIEW_REQUIRED | READY_TO_APPLY | ALL_PASS
    if stale_audio:
        overall = "REVIEW_REQUIRED"
        notes.append("STALE_AUDIO: review results were recorded against different audio hashes than the current WAV files")
    elif results_has_issue or line_state == "REVIEW_REQUIRED" or term_state == "REVIEW_REQUIRED":
        overall = "REVIEW_REQUIRED"
        if results_has_issue and not info["issue"]:
            notes.append("Human issue exists in review results; apply_audio_review.py has not yet synchronized pronunciation metadata.")
    elif results_state == "ALL_PASS":
        overall = "ALL_PASS"
        if term_state != "ALL_PASS":
            warnings.append("review results show ALL_PASS but pronunciation.json has not been synchronized (run tools/apply_audio_review.py --apply)")
    elif results_state == "READY_TO_APPLY":
        overall = "READY_TO_APPLY"
    else:
        overall = "DRAFT"

    info.update({
        "state": overall,
        "line_state": line_state, "line_counts": line_counts,
        "term_state": term_state,
        "line_has_issue": line_issue, "results_has_issue": results_has_issue,
        "results_valid": results_partial_ok, "results_complete": results_complete,
        "res_errors": res_errors, "stale_audio": stale_audio,
        "counts": {"spoken": n_spoken, "verified": len(info["verified"]), "issue": len(info["issue"]),
                   "pending": len(info["pending"]), "display_only": len(info["display_only"])},
        "warnings": warnings, "notes": notes, "errors": errors,
    })
    return info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pron", default=str(PRON))
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--results", default=str(RESULTS))
    ap.add_argument("--lines-dir", default=str(LINES))
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args()
    root = Path(args.root); lines_dir = Path(args.lines_dir); results_path = Path(args.results)

    errors: list[str] = []
    warnings: list[str] = []
    manifest_path = Path(args.manifest)
    pron = lib.load_json(Path(args.pron))
    tl = lib.load_json(SCRIPT.parent / "timeline.json")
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

    blocking = list(errors) + (rev["notes"] if rev and rev["state"] == "REVIEW_REQUIRED" else [])
    ok = not blocking and not (rev and rev["state"] == "REVIEW_REQUIRED")
    print("PASS" if ok else "FAIL")
    print(f"lines={len(lines)}")
    print(f"raw_mp3={stats['raw_mp3']} selected_mp3={stats['selected_mp3']} line_wav={stats['line_wav']} hash_in_log={stats['hash_in_log']}")
    print(f"format_errors={stats['format_errors']} duration_mismatch={stats['duration_mismatch']} selected_mismatch={stats['selected_mismatch']} hash_missing={stats['hash_missing']}")
    print(f"master={'present' if master_ok else 'missing'} master_sec={master_sec}")
    print(f"pacing_version={pacing.get('pacing_version')} gaps_total={sum(gaps.values()):.2f}s head={pacing.get('head_sec')} tail={pacing.get('tail_sec')}")
    if rev:
        c = rev["counts"]
        print(f"pronunciation spoken={c['spoken']} verified={c['verified']} issue={c['issue']} pending={c['pending']} display_only={c['display_only']}")
        print(f"LINE_AUDIO_REVIEW={rev['line_state']} counts={rev['line_counts']}")
        print(f"TERM_PRONUNCIATION_REVIEW={rev['term_state']}")
        print(f"OVERALL_AUDIO_REVIEW={rev['state']} results_valid={rev['results_valid']} results_complete={rev['results_complete']} stale_audio={rev['stale_audio']}")
        print(f"AUDIO_REVIEW={rev['state']}")
        for w in rev["warnings"]:
            print("WARNING", w)
        for n in rev["notes"]:
            print("NOTE", n)
        if rev["state"] == "DRAFT":
            print("WARNING audio human review is still PENDING/DRAFT (objective file checks only; pronunciation NOT verified by a human)")
        elif rev["state"] == "READY_TO_APPLY":
            print("WARNING audio review complete but contains UNCERTAIN verdicts; uncertain is NOT pass (not all verified)")
        elif rev["state"] == "REVIEW_REQUIRED":
            print("REVIEW REQUIRED: human listening found audio issue(s) or stale evidence")
    for e in blocking:
        print("ERROR", e)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
