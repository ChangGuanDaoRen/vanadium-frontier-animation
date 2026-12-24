#!/usr/bin/env python3
"""apply_audio_review.py (M11) — apply human listening results to data/pronunciation.json.

Default is DRY-RUN. Use --apply to write (requires a complete, valid results document).

Guarantees:
  - recomputes every line WAV SHA-256 from disk (does not trust stale manifest/results hashes)
  - validates results with require_complete=True (all 13 lines + 17 occurrences judged, global confirmation,
    timezone-aware timestamps, no duplicates/missing/unexpected occurrences)
  - term -> verified_in_audio/human_reviewed_pass only if ALL its occurrences are pass
  - any occurrence issue -> failed_audio_review/human_reviewed_issue
  - uncertain/pending -> term stays pending (no change)
  - never overwrites an existing applied (non-pending) record that conflicts with the new results
  - never invents a reviewer name
  - writes with a backup of the previous pronunciation.json to temp/m11-backups/ + atomic replace
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_review_lib as lib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "data" / "audio-review-manifest.json"
DEFAULT_RESULTS = ROOT / "reports" / "audio-review-results.json"
DEFAULT_PRON = ROOT / "data" / "pronunciation.json"
BACKUP_DIR = ROOT / "temp" / "m11-backups"


def plan_updates(pron: list[dict], manifest: dict, results: dict) -> tuple[list[dict], dict]:
    states = lib.term_review_state(results, manifest)
    man_terms = {t["term_id"]: t for t in manifest["terms"]}
    plan = []
    for t in pron:
        tid = t["term_id"]
        if not t.get("spoken_in_audio"):
            continue
        st = states.get(tid, {"state": "pending", "occurrences": []})
        state = st["state"]
        current = (t.get("tts_verification_status"), t.get("audio_review_status"))
        if state == "pass":
            desired = ("verified_in_audio", "human_reviewed_pass")
        elif state == "issue":
            desired = ("failed_audio_review", "human_reviewed_issue")
        else:
            desired = None
        conflict = False
        if desired is not None and current != ("pending_audio_test", "human_review_required") and current != desired:
            conflict = True
        plan.append({
            "term_id": tid, "display_form": t["display_form"], "state": state,
            "current": current, "desired": desired, "conflict": conflict,
            "occurrences": st["occurrences"],
            "manifest_occurrences": [o["line_id"] for o in man_terms[tid]["occurrences"]],
        })
    counts = {
        "pass": sum(1 for p in plan if p["state"] == "pass"),
        "issue": sum(1 for p in plan if p["state"] == "issue"),
        "uncertain": sum(1 for p in plan if p["state"] == "uncertain"),
        "pending": sum(1 for p in plan if p["state"] == "pending"),
        "conflicts": sum(1 for p in plan if p["conflict"]),
    }
    return plan, counts


def apply_plan(pron: list[dict], plan: list[dict], results: dict, manifest: dict) -> tuple[int, int]:
    by_id = {t["term_id"]: t for t in pron}
    changed = skipped = 0
    for p in plan:
        t = by_id[p["term_id"]]
        if p["conflict"] or p["desired"] is None:
            if p["conflict"]:
                skipped += 1
            continue
        t["tts_verification_status"], t["audio_review_status"] = p["desired"]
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
    return changed, skipped


def atomic_write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
    data = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    ap.add_argument("--results", default=str(DEFAULT_RESULTS))
    ap.add_argument("--pron", default=str(DEFAULT_PRON))
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    pron_path = Path(args.pron)
    manifest = lib.load_json(Path(args.manifest))
    pron = lib.load_json(pron_path)
    results_path = Path(args.results)
    if not results_path.exists():
        print(f"no review results at {results_path}")
        print("=> nothing to apply; all spoken terms stay pending_audio_test / human_review_required")
        return 0
    results = lib.load_json(results_path)
    current = lib.line_hashes(manifest, root)  # recomputed from disk
    for l in manifest["lines"]:
        if current.get(l["line_id"]) != l["sha256"]:
            print(f"FAIL: manifest hash for {l['line_id']} does not match current WAV on disk; rebuild manifest first")
            return 2
    errors, summary = lib.validate_results(results, manifest, current_hashes=current, require_complete=True)
    if errors:
        print("FAIL: results are not complete/valid; nothing applied")
        for e in errors[:40]:
            print("ERROR", e)
        if len(errors) > 40:
            print(f"... and {len(errors)-40} more")
        print(f"summary: all_reviewed={summary['all_reviewed']} all_pass={summary['all_pass']} has_issue={summary['has_issue']} has_uncertain={summary['has_uncertain']}")
        return 2

    plan, counts = plan_updates(pron, manifest, results)
    print("mode:", "APPLY" if args.apply else "DRY-RUN (use --apply to write)")
    print(f"reviewed_at={results.get('reviewed_at')} reviewer={results.get('reviewer','')!r} confirmed_human_listened={results.get('confirmed_human_listened')}")
    print(f"lines={summary['lines']} occurrences={summary['occurrences']} overall={lib.overall_state(summary)}")
    print(f"terms: pass={counts['pass']} issue={counts['issue']} uncertain={counts['uncertain']} pending={counts['pending']} conflicts={counts['conflicts']}")
    for p in plan:
        act = ("CONFLICT (skip)" if p["conflict"] else
               ("apply " + "/".join(p["desired"]) if p["desired"] else "leave pending"))
        print(f"  {p['term_id']} {p['display_form']}: {p['state']} -> {act}  ({', '.join(o['line_id'] + '=' + o['verdict'] for o in p['occurrences'])})")

    if args.apply:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = BACKUP_DIR / f"pronunciation.{stamp}.json"
        backup.write_bytes(pron_path.read_bytes())
        print(f"backup: {backup}")
        changed, skipped = apply_plan(pron, plan, results, manifest)
        atomic_write_json(pron_path, pron)
        print(f"applied: {changed} terms updated, {skipped} conflicts skipped; wrote {pron_path}")
        if skipped:
            print("WARNING: conflicting pre-existing applied records were left unchanged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
