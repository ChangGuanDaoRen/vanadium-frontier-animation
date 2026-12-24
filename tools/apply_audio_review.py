#!/usr/bin/env python3
"""apply_audio_review.py — apply human listening results to data/pronunciation.json (M10).

Default is DRY-RUN (prints planned changes, writes nothing). Use --apply to write.

Rules (per spoken term):
  - all occurrences pass   -> tts_verification_status=verified_in_audio, audio_review_status=human_reviewed_pass
  - any occurrence issue   -> tts_verification_status=failed_audio_review, audio_review_status=human_reviewed_issue
  - any uncertain/pending  -> leave the term as pending (no change)
Display-only terms (spoken_in_audio=false) are never touched.

Validation before applying: schema, human confirmation, ISO timestamps, audio SHA-256 against the current
files, all 13 lines reviewed (not pending), all 14 spoken terms with all occurrences present, no missing terms.
No reviewer name is invented; whatever the reviewer typed (may be empty) is stored as-is.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_review_lib as lib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "data" / "audio-review-manifest.json"
DEFAULT_RESULTS = ROOT / "reports" / "audio-review-results.json"
DEFAULT_PRON = ROOT / "data" / "pronunciation.json"


def plan_updates(pron: list[dict], manifest: dict, results: dict) -> tuple[list[dict], dict]:
    """Return (plan rows, counts). Pure function; does not mutate pron."""
    states = lib.term_review_state(results, manifest)
    man_terms = {t["term_id"]: t for t in manifest["terms"]}
    plan = []
    for t in pron:
        tid = t["term_id"]
        if not t.get("spoken_in_audio"):
            continue
        st = states.get(tid, {"state": "pending", "occurrences": []})
        state = st["state"]
        if state == "pass":
            action = "verified_in_audio / human_reviewed_pass"
        elif state == "issue":
            action = "failed_audio_review / human_reviewed_issue"
        elif state == "uncertain":
            action = "leave pending (uncertain)"
        else:
            action = "leave pending (not fully reviewed)"
        plan.append({
            "term_id": tid, "display_form": t["display_form"], "state": state, "action": action,
            "occurrences": st["occurrences"],
            "reviewed_at": results.get("reviewed_at"),
            "reviewer": results.get("reviewer", ""),
            "manifest_occurrences": [o["line_id"] for o in man_terms[tid]["occurrences"]],
        })
    counts = {
        "pass": sum(1 for p in plan if p["state"] == "pass"),
        "issue": sum(1 for p in plan if p["state"] == "issue"),
        "uncertain": sum(1 for p in plan if p["state"] == "uncertain"),
        "pending": sum(1 for p in plan if p["state"] == "pending"),
    }
    return plan, counts


def apply_plan(pron: list[dict], plan: list[dict], results: dict, manifest: dict) -> int:
    """Mutate pron entries per plan. Returns number of entries changed."""
    man_lines = {l["line_id"]: l for l in manifest["lines"]}
    changed = 0
    by_id = {t["term_id"]: t for t in pron}
    for p in plan:
        t = by_id[p["term_id"]]
        if p["state"] == "pass":
            t["tts_verification_status"] = "verified_in_audio"
            t["audio_review_status"] = "human_reviewed_pass"
        elif p["state"] == "issue":
            t["tts_verification_status"] = "failed_audio_review"
            t["audio_review_status"] = "human_reviewed_issue"
        else:
            continue
        t["audio_review"] = {
            "schema_version": "1.0",
            "reviewed_at": results.get("reviewed_at"),
            "reviewer": results.get("reviewer", ""),
            "confirmed_human_listened": True,
            "result": p["state"],
            "occurrences": [
                {"line_id": o["line_id"], "phrase": o["phrase"], "sha256": o["sha256"], "verdict": o["verdict"], "notes": o["notes"]}
                for o in p["occurrences"]
            ],
            "audio_sha256": sorted({o["sha256"] for o in p["occurrences"] if o.get("sha256")}),
        }
        changed += 1
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    ap.add_argument("--results", default=str(DEFAULT_RESULTS))
    ap.add_argument("--pron", default=str(DEFAULT_PRON))
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    manifest = lib.load_json(Path(args.manifest))
    pron = lib.load_json(Path(args.pron))
    results_path = Path(args.results)
    if not results_path.exists():
        print(f"no review results at {results_path}")
        print("=> nothing to apply; all spoken terms stay pending_audio_test / human_review_required")
        return 0
    results = lib.load_json(results_path)
    cur = lib.line_hashes(manifest, ROOT)
    errors, summary = lib.validate_results(results, manifest, current_hashes=cur, require_complete=True)
    if errors:
        print("FAIL: results are not valid/complete; nothing applied")
        for e in errors[:40]:
            print("ERROR", e)
        if len(errors) > 40:
            print(f"... and {len(errors)-40} more")
        return 2

    plan, counts = plan_updates(pron, manifest, results)
    print("mode:", "APPLY" if args.apply else "DRY-RUN (use --apply to write)")
    print(f"reviewed_at={results.get('reviewed_at')} reviewer={results.get('reviewer','')!r} confirmed_human_listened={results.get('confirmed_human_listened')}")
    print(f"lines={summary['lines']} occurrences={summary['occurrences']}")
    print(f"terms: pass={counts['pass']} issue={counts['issue']} uncertain={counts['uncertain']} pending={counts['pending']}")
    for p in plan:
        print(f"  {p['term_id']} {p['display_form']}: {p['action']}  (occurrences: {', '.join(o['line_id'] + '=' + o['verdict'] for o in p['occurrences'])})")

    if args.apply:
        n = apply_plan(pron, plan, results, manifest)
        Path(args.pron).write_text(json.dumps(pron, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"applied: {n} terms updated in {args.pron}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
