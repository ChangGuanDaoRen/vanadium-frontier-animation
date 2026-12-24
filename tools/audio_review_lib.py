#!/usr/bin/env python3
"""audio_review_lib.py (M11) — shared logic for the human audio review workflow.

Pure standard library. Used by:
  - tools/audio_review_server.py (validate POSTed results before saving)
  - tools/apply_audio_review.py  (validate + compute status transitions)
  - tools/check_audio.py         (audit pronunciation.json against review evidence)
  - tests/test_audio_review.py, tests/test_audio_review_server.py

M11 changes:
  - partial progress is a first-class state: confirmed_human_listened=false is allowed and saved;
    every non-pending line / occurrence must still be human_confirmed + played_to_end + tz timestamp;
  - confirmed_human_listened=true requires ALL 13 lines and ALL 17 spoken occurrences to be non-pending
    (each with human_confirmed/played_to_end/valid tz timestamp) — it means "all reviewed", not "all pass";
  - timestamps must carry a timezone offset (ISO-8601 with Z or +hh:mm);
  - duplicate / missing / unexpected occurrences are rejected; terms[] must agree with lines[].term_checks;
  - summary separates all_reviewed / all_pass / has_issue / has_uncertain / pending;
  - issue in a line's overall verdict is separate from term pronunciation verdicts and blocks ALL_PASS.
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
    """Parse an ISO-8601 timestamp that MUST include a timezone offset (Z or ±hh:mm)."""
    if not isinstance(ts, str) or not ts.strip():
        return None
    s = ts.strip()
    if s.endswith("Z") or s.endswith("z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None
    return dt


def line_hashes(manifest: dict, root: Path) -> dict[str, str]:
    out = {}
    for line in manifest["lines"]:
        out[line["line_id"]] = sha256_file(Path(root) / line["audio_file"])
    return out


def _validate_line(item, ml, man_lines, man_display, current_hashes, summary, errors):
    lid = item.get("line_id")
    if lid not in man_lines:
        errors.append(f"unknown line_id {lid!r}")
        return None, None
    if item.get("sha256") != ml["sha256"]:
        errors.append(f"{lid}: sha256 does not match manifest")
    elif current_hashes is not None and item.get("sha256") != current_hashes.get(lid):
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
    if not isinstance(item.get("notes", ""), str):
        errors.append(f"{lid}: notes must be a string")
    if verdict != "pending":
        if item.get("human_confirmed") is not True:
            errors.append(f"{lid}: non-pending verdict requires human_confirmed=true")
        if item.get("played_to_end") is not True:
            errors.append(f"{lid}: non-pending verdict requires played_to_end=true")
        if parse_iso(item.get("checked_at")) is None:
            errors.append(f"{lid}: checked_at must be ISO-8601 with timezone for non-pending verdict")
    elif item.get("checked_at") not in (None, ""):
        errors.append(f"{lid}: pending line must not carry checked_at")
    want_terms = {o["term_id"] for o in ml["term_occurrences"]}
    checks = item.get("term_checks", [])
    if not isinstance(checks, list):
        errors.append(f"{lid}: term_checks must be an array"); checks = []
    got_terms = {}
    for chk in checks:
        if not isinstance(chk, dict):
            errors.append(f"{lid}: term_check must be an object"); continue
        tid = chk.get("term_id")
        if tid in man_display:
            errors.append(f"{lid}: display-only term {tid} must not be audio-reviewed"); continue
        if tid not in want_terms:
            errors.append(f"{lid}: term {tid} is not a spoken occurrence in this line"); continue
        if tid in got_terms:
            errors.append(f"{lid}: duplicate term check {tid}"); continue
        got_terms[tid] = chk
        tv = chk.get("verdict")
        if tv not in VERDICTS:
            errors.append(f"{lid}/{tid}: invalid verdict {tv!r}"); tv = "pending"
        summary["occurrences"][tv] = summary["occurrences"].get(tv, 0) + 1
        if not isinstance(chk.get("notes", ""), str):
            errors.append(f"{lid}/{tid}: notes must be a string")
        if tv != "pending":
            if parse_iso(chk.get("checked_at")) is None:
                errors.append(f"{lid}/{tid}: checked_at must be ISO-8601 with timezone for non-pending verdict")
            if verdict == "pending":
                errors.append(f"{lid}/{tid}: occurrence can only be judged when its line has a non-pending verdict")
            elif item.get("human_confirmed") is not True or item.get("played_to_end") is not True:
                errors.append(f"{lid}/{tid}: occurrence judged but line is not human_confirmed+played_to_end")
    for tid in sorted(want_terms - set(got_terms)):
        errors.append(f"{lid}: missing term check for {tid}")
        summary["occurrences"]["pending"] = summary["occurrences"].get("pending", 0) + 1
    return verdict, {tid: (c.get("verdict") if c.get("verdict") in VERDICTS else "pending") for tid, c in got_terms.items()}


def validate_results(payload, manifest: dict, current_hashes: dict[str, str] | None = None,
                     require_complete: bool = False, require_global_confirmed: bool | None = None) -> tuple[list[str], dict]:
    """Validate a results document. Returns (errors, summary).

    Partial documents (confirmed_human_listened=false) are valid as long as every non-pending item
    is consistent. Setting confirmed_human_listened=true (or require_complete=True) requires ALL
    13 lines and ALL spoken occurrences to be non-pending and complete.
    """
    errors: list[str] = []
    summary = {
        "lines": {}, "occurrences": {}, "terms": {},
        "all_reviewed": False, "all_pass": False, "has_issue": False, "has_uncertain": False,
        "pending": 0, "global_confirmed": False,
    }
    if not isinstance(payload, dict):
        return ["results document must be an object"], summary
    if payload.get("schema_version") != "1.0":
        errors.append(f"schema_version must be 1.0, got {payload.get('schema_version')!r}")
    if payload.get("script_version") != manifest.get("script_version"):
        errors.append("script_version does not match manifest")
    confirmed = payload.get("confirmed_human_listened")
    if not isinstance(confirmed, bool):
        errors.append("confirmed_human_listened must be a boolean")
        confirmed = False
    summary["global_confirmed"] = confirmed
    if payload.get("reviewed_at") not in (None, "") and parse_iso(payload.get("reviewed_at")) is None:
        errors.append("reviewed_at must be ISO-8601 with timezone")
    reviewer = payload.get("reviewer")
    if reviewer is not None and not isinstance(reviewer, str):
        errors.append("reviewer must be a string (may be empty)")

    man_lines = {l["line_id"]: l for l in manifest["lines"]}
    man_terms = {t["term_id"]: t for t in manifest["terms"]}
    man_display = {t["term_id"] for t in manifest.get("display_only_terms", [])}
    hash_src = current_hashes if current_hashes is not None else {lid: l["sha256"] for lid, l in man_lines.items()}

    lines = payload.get("lines")
    if not isinstance(lines, list):
        errors.append("lines must be an array"); lines = []
    seen_lines = set()
    line_verdicts: dict[str, str] = {}
    line_term_verdicts: dict[tuple[str, str], str] = {}
    for item in lines:
        if not isinstance(item, dict):
            errors.append("line entry must be an object"); continue
        lid = item.get("line_id")
        if lid in seen_lines:
            errors.append(f"duplicate line_id {lid}"); continue
        if lid in man_lines:
            seen_lines.add(lid)
        verdict, tvs = _validate_line(item, man_lines.get(lid, {}), man_lines, man_display, current_hashes, summary, errors)
        if verdict is not None:
            line_verdicts[lid] = verdict
            for tid, tv in (tvs or {}).items():
                line_term_verdicts[(tid, lid)] = tv
    for lid in man_lines:
        if lid not in seen_lines:
            errors.append(f"missing line {lid}")
            summary["lines"]["pending"] = summary["lines"].get("pending", 0) + 1

    terms = payload.get("terms")
    if not isinstance(terms, list):
        errors.append("terms must be an array"); terms = []
    seen_terms = set()
    for item in terms:
        if not isinstance(item, dict):
            errors.append("term entry must be an object"); continue
        tid = item.get("term_id")
        if tid in man_display:
            errors.append(f"display-only term {tid} must not appear in terms review"); continue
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
            key = (lid, occ.get("phrase"))
            if key not in want_occ:
                errors.append(f"{tid}: unexpected occurrence {lid}/{occ.get('phrase')!r}"); continue
            if key in got_occ:
                errors.append(f"{tid}: duplicate occurrence {lid}/{occ.get('phrase')!r}"); continue
            got_occ.add(key)
            ov = occ.get("verdict")
            if ov not in VERDICTS:
                errors.append(f"{tid}/{lid}: invalid verdict {ov!r}"); ov = "pending"
            if occ.get("sha256") != man_lines[lid]["sha256"]:
                errors.append(f"{tid}/{lid}: sha256 does not match manifest")
            elif current_hashes is not None and occ.get("sha256") != hash_src.get(lid):
                errors.append(f"{tid}/{lid}: sha256 does not match current audio file")
            if (tid, lid) in line_term_verdicts and line_term_verdicts[(tid, lid)] != ov:
                errors.append(f"{tid}/{lid}: terms[] verdict disagrees with lines[].term_checks")
            if ov != "pending" and parse_iso(occ.get("checked_at")) is None:
                errors.append(f"{tid}/{lid}: checked_at must be ISO-8601 with timezone for non-pending occurrence")
        for lid, phrase in sorted(want_occ - got_occ):
            errors.append(f"{tid}: missing occurrence {lid}/{phrase!r}")
    for tid in man_terms:
        if tid not in seen_terms:
            errors.append(f"missing term {tid}")

    # aggregate term state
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

    line_issue = summary["lines"].get("issue", 0) > 0
    occ_issue = summary["occurrences"].get("issue", 0) > 0
    line_pending = summary["lines"].get("pending", 0) > 0 or any(v == "pending" for v in line_verdicts.values()) or len(line_verdicts) < len(man_lines)
    occ_pending = summary["occurrences"].get("pending", 0) > 0 or any(v == "pending" for v in line_term_verdicts.values())
    uncertain = (summary["lines"].get("uncertain", 0) > 0 or summary["occurrences"].get("uncertain", 0) > 0)
    summary["has_issue"] = bool(line_issue or occ_issue)
    summary["has_uncertain"] = bool(uncertain)
    summary["all_reviewed"] = (not line_pending) and (not occ_pending) and len(seen_lines) == len(man_lines) and len(seen_terms) == len(man_terms)
    total_occ = sum(len(t["occurrences"]) for t in man_terms.values())
    summary["all_pass"] = (
        summary["all_reviewed"]
        and not summary["has_issue"]
        and not summary["has_uncertain"]
        and summary["lines"].get("pass", 0) == len(man_lines)
        and summary["occurrences"].get("pass", 0) == total_occ
    )
    summary["pending"] = (summary["lines"].get("pending", 0) + summary["occurrences"].get("pending", 0))

    # completeness requirements
    need_complete = require_complete or confirmed is True or require_global_confirmed is True
    if need_complete:
        if require_complete or require_global_confirmed:
            if confirmed is not True:
                errors.append("confirmed_human_listened must be true for a complete submission")
        if confirmed is True:
            if not summary["all_reviewed"]:
                errors.append("confirmed_human_listened=true requires all 13 lines and all 17 spoken occurrences to be reviewed (non-pending)")
            if parse_iso(payload.get("reviewed_at")) is None:
                errors.append("confirmed_human_listened=true requires reviewed_at (ISO-8601 with timezone)")
    if require_complete and not summary["all_reviewed"]:
        errors.append("results are not complete: some lines or occurrences are still pending/missing")
    return errors, summary


def overall_state(summary: dict) -> str:
    """Canonical review state shared with the browser page:
    DRAFT | REVIEW_REQUIRED | READY_TO_APPLY | ALL_PASS.

    DRAFT: incomplete, or complete positions but not yet a valid complete submission
           (confirmed_human_listened=true); a satisfied checklist without complete submission is NOT ALL_PASS.
    REVIEW_REQUIRED: any line or occurrence verdict is issue.
    ALL_PASS: complete submission, every line pass, every occurrence pass, all confirmed/played,
              no uncertain, no issue (global confirmed + all reviewed + all pass).
    READY_TO_APPLY: complete submission, everything judged, no issue, but at least one uncertain.
    """
    if summary.get("has_issue"):
        return "REVIEW_REQUIRED"
    if not summary.get("global_confirmed") or not summary.get("all_reviewed"):
        return "DRAFT"
    return "ALL_PASS" if summary.get("all_pass") else "READY_TO_APPLY"


def term_review_state(results, manifest: dict) -> dict[str, dict]:
    """Derive per-term review state from a results document (or None)."""
    out = {}
    man_terms = {t["term_id"]: t for t in manifest["terms"]}
    line_verdicts: dict[tuple[str, str], tuple[str, dict]] = {}
    line_status: dict[str, dict] = {}
    if isinstance(results, dict):
        for line in results.get("lines", []) or []:
            if not isinstance(line, dict):
                continue
            line_status[line.get("line_id")] = {
                "verdict": line.get("verdict", "pending"),
                "human_confirmed": line.get("human_confirmed") is True,
                "played_to_end": line.get("played_to_end") is True,
            }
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
                "line_status": line_status.get(o["line_id"], {"verdict": "pending"}),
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


def line_review_state(results, manifest: dict) -> dict[str, dict]:
    """Per-line audio quality review state from results (or defaults)."""
    out = {}
    res_lines = {}
    if isinstance(results, dict):
        for line in results.get("lines", []) or []:
            if isinstance(line, dict):
                res_lines[line.get("line_id")] = line
    for ml in manifest["lines"]:
        lid = ml["line_id"]
        r = res_lines.get(lid)
        if not r:
            out[lid] = {"verdict": "pending", "human_confirmed": False, "played_to_end": False, "has_issue": False, "sha_matches": None}
            continue
        out[lid] = {
            "verdict": r.get("verdict", "pending"),
            "human_confirmed": r.get("human_confirmed") is True,
            "played_to_end": r.get("played_to_end") is True,
            "has_issue": r.get("verdict") == "issue",
            "sha_matches": r.get("sha256") == ml["sha256"],
        }
    return out
