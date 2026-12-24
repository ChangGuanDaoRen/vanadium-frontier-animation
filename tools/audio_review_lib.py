#!/usr/bin/env python3
"""audio_review_lib.py — shared logic for the human audio review workflow (M10).

Pure standard library. Used by:
  - tools/audio_review_server.py (validate POSTed results before saving)
  - tools/apply_audio_review.py  (validate + compute status transitions)
  - tools/check_audio.py         (audit pronunciation.json against review evidence)
  - tests/test_audio_review.py
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

VERDICTS = ("pass", "issue", "uncertain", "pending")
ALLOWED_STATUS = {
    ("pending_audio_test", "human_review_required"),
    ("verified_in_audio", "human_reviewed_pass"),
    ("failed_audio_review", "human_reviewed_issue"),
}


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_iso(ts) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    s = ts.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def line_hashes(manifest: dict, root: Path) -> dict[str, str]:
    out = {}
    for line in manifest["lines"]:
        out[line["line_id"]] = sha256_file(root / line["audio_file"])
    return out


def validate_results(payload, manifest: dict, current_hashes: dict[str, str] | None = None,
                     require_complete: bool = False) -> tuple[list[str], dict]:
    """Validate a results document against the manifest.

    Returns (errors, summary). Schema errors are always reported; when require_complete is True,
    a document with pending/missing items is also an error.
    """
    errors: list[str] = []
    summary = {"lines": {}, "occurrences": {}, "terms": {}, "complete": False}

    if not isinstance(payload, dict):
        return ["results document must be an object"], summary
    if payload.get("schema_version") != "1.0":
        errors.append(f"schema_version must be 1.0, got {payload.get('schema_version')!r}")
    if payload.get("script_version") != manifest.get("script_version"):
        errors.append("script_version does not match manifest")
    if payload.get("confirmed_human_listened") is not True:
        errors.append("confirmed_human_listened must be true (human must confirm they actually listened)")
    if parse_iso(payload.get("reviewed_at")) is None:
        errors.append("reviewed_at must be an ISO-8601 timestamp")
    reviewer = payload.get("reviewer")
    if reviewer is not None and not isinstance(reviewer, str):
        errors.append("reviewer must be a string (may be empty)")

    man_lines = {l["line_id"]: l for l in manifest["lines"]}
    man_terms = {t["term_id"]: t for t in manifest["terms"]}
    man_display = {t["term_id"] for t in manifest.get("display_only_terms", [])}
    hash_src = current_hashes if current_hashes is not None else {lid: l["sha256"] for lid, l in man_lines.items()}

    # ---- lines ----
    lines = payload.get("lines")
    if not isinstance(lines, list):
        errors.append("lines must be an array")
        lines = []
    seen_lines = set()
    line_term_verdicts: dict[tuple[str, str], str] = {}
    for item in lines:
        if not isinstance(item, dict):
            errors.append("line entry must be an object"); continue
        lid = item.get("line_id")
        if lid not in man_lines:
            errors.append(f"unknown line_id {lid!r}"); continue
        if lid in seen_lines:
            errors.append(f"duplicate line_id {lid}"); continue
        seen_lines.add(lid)
        ml = man_lines[lid]
        if item.get("sha256") != ml["sha256"]:
            errors.append(f"{lid}: sha256 does not match manifest")
        if current_hashes is not None and item.get("sha256") != hash_src.get(lid):
            errors.append(f"{lid}: sha256 does not match current audio file")
        if item.get("audio_file") not in (None, ml["audio_file"]):
            errors.append(f"{lid}: audio_file mismatch")
        verdict = item.get("verdict")
        if verdict not in VERDICTS:
            errors.append(f"{lid}: invalid verdict {verdict!r}")
            verdict = "pending"
        summary["lines"][verdict] = summary["lines"].get(verdict, 0) + 1
        if not isinstance(item.get("played_to_end"), bool):
            errors.append(f"{lid}: played_to_end must be boolean")
        if not isinstance(item.get("human_confirmed"), bool):
            errors.append(f"{lid}: human_confirmed must be boolean")
        if verdict != "pending":
            if item.get("human_confirmed") is not True:
                errors.append(f"{lid}: non-pending verdict requires human_confirmed=true")
            if parse_iso(item.get("checked_at")) is None:
                errors.append(f"{lid}: checked_at must be ISO-8601 for non-pending verdict")
            if require_complete and item.get("played_to_end") is not True:
                errors.append(f"{lid}: audio was not played to the end")
        if not isinstance(item.get("notes", ""), str):
            errors.append(f"{lid}: notes must be a string")
        # term checks in this line must match the manifest occurrences exactly
        want_terms = {o["term_id"] for o in ml["term_occurrences"]}
        checks = item.get("term_checks", [])
        if not isinstance(checks, list):
            errors.append(f"{lid}: term_checks must be an array"); checks = []
        got_terms = set()
        for chk in checks:
            if not isinstance(chk, dict):
                errors.append(f"{lid}: term_check must be an object"); continue
            tid = chk.get("term_id")
            if tid in man_display:
                errors.append(f"{lid}: display-only term {tid} must not be audio-reviewed")
                continue
            if tid not in want_terms:
                errors.append(f"{lid}: term {tid} is not a spoken occurrence in this line")
                continue
            if tid in got_terms:
                errors.append(f"{lid}: duplicate term check {tid}")
                continue
            got_terms.add(tid)
            tv = chk.get("verdict")
            if tv not in VERDICTS:
                errors.append(f"{lid}/{tid}: invalid verdict {tv!r}"); tv = "pending"
            summary["occurrences"][tv] = summary["occurrences"].get(tv, 0) + 1
            if tv != "pending":
                if parse_iso(chk.get("checked_at")) is None:
                    errors.append(f"{lid}/{tid}: checked_at must be ISO-8601 for non-pending verdict")
                if not isinstance(chk.get("notes", ""), str):
                    errors.append(f"{lid}/{tid}: notes must be a string")
            line_term_verdicts[(tid, lid)] = tv
        for tid in sorted(want_terms - got_terms):
            errors.append(f"{lid}: missing term check for {tid}")
            if require_complete:
                summary["occurrences"]["pending"] = summary["occurrences"].get("pending", 0) + 1
    for lid in man_lines:
        if lid not in seen_lines:
            errors.append(f"missing line {lid}")
            summary["lines"]["pending"] = summary["lines"].get("pending", 0) + 1

    # ---- terms ----
    terms = payload.get("terms")
    if not isinstance(terms, list):
        errors.append("terms must be an array")
        terms = []
    seen_terms = set()
    for item in terms:
        if not isinstance(item, dict):
            errors.append("term entry must be an object"); continue
        tid = item.get("term_id")
        if tid in man_display:
            errors.append(f"display-only term {tid} must not appear in terms review")
            continue
        if tid not in man_terms:
            errors.append(f"unknown term_id {tid!r}"); continue
        if tid in seen_terms:
            errors.append(f"duplicate term_id {tid}"); continue
        seen_terms.add(tid)
        want_occ = {(o["line_id"], o["phrase"]) for o in man_terms[tid]["occurrences"]}
        occ_list = item.get("occurrences", [])
        if not isinstance(occ_list, list):
            errors.append(f"{tid}: occurrences must be an array"); occ_list = []
        got_occ = set()
        for occ in occ_list:
            if not isinstance(occ, dict):
                errors.append(f"{tid}: occurrence must be an object"); continue
            lid = occ.get("line_id")
            if (lid, occ.get("phrase")) not in want_occ:
                errors.append(f"{tid}: unexpected occurrence {lid}/{occ.get('phrase')!r}")
                continue
            got_occ.add((lid, occ.get("phrase")))
            ov = occ.get("verdict")
            if ov not in VERDICTS:
                errors.append(f"{tid}/{lid}: invalid verdict {ov!r}"); ov = "pending"
            if (tid, lid) in line_term_verdicts and line_term_verdicts[(tid, lid)] != ov:
                errors.append(f"{tid}/{lid}: terms[] verdict disagrees with lines[].term_checks")
            if occ.get("sha256") != man_lines[lid]["sha256"]:
                errors.append(f"{tid}/{lid}: sha256 does not match manifest")
            if require_complete and ov == "pending":
                errors.append(f"{tid}/{lid}: occurrence still pending")
        for miss in sorted(want_occ - got_occ):
            errors.append(f"{tid}: missing occurrence {miss[0]}")
        if require_complete and len(got_occ) != len(want_occ):
            pass  # already reported
    for tid in man_terms:
        if tid not in seen_terms:
            errors.append(f"missing term {tid}")

    # aggregate term status from occurrences
    for tid, mt in man_terms.items():
        vs = [line_term_verdicts.get((tid, o["line_id"]), "pending") for o in mt["occurrences"]]
        if any(v == "issue" for v in vs):
            agg = "issue"
        elif any(v == "pending" for v in vs):
            agg = "pending"
        elif any(v == "uncertain" for v in vs):
            agg = "uncertain"
        else:
            agg = "pass"
        summary["terms"][tid] = agg

    summary["complete"] = (
        not errors
        and payload.get("confirmed_human_listened") is True
        and parse_iso(payload.get("reviewed_at")) is not None
        and all(summary["lines"].get(k, 0) == 0 for k in ("pending",))
        and len(lines) == len(man_lines)
        and all(v == "pass" for v in summary["terms"].values())
    )
    if require_complete:
        if summary["lines"].get("pending", 0) or len([l for l in payload.get("lines", []) if isinstance(l, dict) and l.get("verdict") != "pending"]) < len(man_lines):
            errors.append("not all 13 lines have a non-pending verdict")
        if payload.get("confirmed_human_listened") is not True:
            errors.append("human confirmation missing")
    return errors, summary


def term_review_state(results, manifest: dict) -> dict[str, dict]:
    """Derive per-term review state from a results document (or None)."""
    out = {}
    man_terms = {t["term_id"]: t for t in manifest["terms"]}
    line_verdicts: dict[tuple[str, str], tuple[str, dict]] = {}
    if isinstance(results, dict):
        for line in results.get("lines", []) or []:
            if not isinstance(line, dict):
                continue
            for chk in line.get("term_checks", []) or []:
                if isinstance(chk, dict) and isinstance(chk.get("term_id"), str):
                    line_verdicts[(chk["term_id"], line.get("line_id"))] = (
                        chk.get("verdict", "pending"),
                        {"sha256": line.get("sha256"), "notes": chk.get("notes", ""), "checked_at": chk.get("checked_at")},
                    )
    for tid, mt in man_terms.items():
        occ = []
        for o in mt["occurrences"]:
            v, extra = line_verdicts.get((tid, o["line_id"]), ("pending", {}))
            occ.append({
                "line_id": o["line_id"],
                "phrase": o["phrase"],
                "verdict": v,
                "sha256": extra.get("sha256"),
                "notes": extra.get("notes", ""),
                "checked_at": extra.get("checked_at"),
            })
        verdicts = [x["verdict"] for x in occ]
        if any(v == "issue" for v in verdicts):
            state = "issue"
        elif any(v == "pending" for v in verdicts):
            state = "pending"
        elif any(v == "uncertain" for v in verdicts):
            state = "uncertain"
        else:
            state = "pass"
        out[tid] = {"state": state, "occurrences": occ}
    return out
