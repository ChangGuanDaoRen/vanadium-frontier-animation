#!/usr/bin/env python3
"""M1 evidence validator.

Checks data/sources.json, data/evidence.json and content-brief references.
Standard library only. Exit 0 on PASS, 1 on FAIL.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_PATH = ROOT / "data" / "sources.json"
EVIDENCE_PATH = ROOT / "data" / "evidence.json"
CONTENT_BRIEF_PATH = ROOT / "docs" / "01-content-brief.md"
CHEMISTRY_DOCS = [
    ROOT / "docs" / "00-research-review.md",
    ROOT / "docs" / "01-content-brief.md",
    ROOT / "reports" / "20261223-钒前沿动画-研究结论与执行方案.md",
]

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
EID_RE = re.compile(r"\bE-\d{3}\b")

VALID_STATUS = {"verified", "pending", "rejected"}
VALID_CONFIDENCE = {"high", "medium", "low"}
VALID_SOURCE_TYPE = {"primary", "review", "supplementary"}
VALID_EVIDENCE_BASIS = {
    "direct_measurement",
    "paper_statement",
    "cited_literature_value",
    "review_synthesis",
    "review_statement",
    "author_interpretation",
    "mixed",
}
VALID_COMPONENT_BASIS = {
    "direct_measurement",
    "paper_statement",
    "cited_literature_value",
    "review_synthesis",
    "review_statement",
    "author_interpretation",
}

SOURCE_REQUIRED = [
    "source_id",
    "zotero_item_key",
    "title",
    "authors",
    "publication_year",
    "doi",
    "source_type",
    "full_text_verified",
    "pdf_attachment_key",
    "notes",
]

EVIDENCE_REQUIRED = [
    "evidence_id",
    "topic",
    "claim",
    "value",
    "unit",
    "conditions",
    "source_id",
    "pdf_page",
    "printed_page",
    "figure_or_table",
    "original_context",
    "source_type",
    "verification_status",
    "confidence",
    "evidence_basis",
    "independent_source_verified",
    "usage_scope",
    "planned_script_line",
    "notes",
]

# Canonical oxidation-state terminology (Unicode formulas only; avoid ambiguous ASCII forms).
SPECIES = {
    "V²⁺": {"correct": "二价", "wrong": ["三价", "四价", "五价"]},
    "V³⁺": {"correct": "三价", "wrong": ["二价", "四价", "五价"]},
    "VO²⁺": {"correct": "四价", "wrong": ["二价", "三价", "五价"]},
    "VO₂⁺": {"correct": "五价", "wrong": ["二价", "三价", "四价"]},
}


def validate_location(loc: dict, where: str) -> list[str]:
    """Validate one source_location object and return problem messages."""
    problems: list[str] = []
    page = loc.get("pdf_page")
    if not isinstance(page, int) or isinstance(page, bool) or page <= 0:
        problems.append(f"pdf_page must be positive integer, got {page!r}")
    for field in ("printed_page", "figure_or_table", "original_context"):
        if not isinstance(loc.get(field), str) or not loc.get(field, "").strip():
            problems.append(f"missing {field}")
    ctx = loc.get("original_context")
    if isinstance(ctx, str) and len(ctx.strip()) < 20:
        problems.append("original_context too short (>=20 chars)")
    return problems


def main() -> int:
    errors: list[str] = []
    stats: dict[str, int] = {}

    def err(where: str, message: str) -> None:
        errors.append(f"{where}: {message}")

    # 1. JSON parse
    try:
        sources = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("FAIL")
        print(f"data/sources.json: JSON parse error: {exc}")
        return 1
    try:
        evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("FAIL")
        print(f"data/evidence.json: JSON parse error: {exc}")
        return 1

    if not isinstance(sources, list):
        err("data/sources.json", "top-level must be a JSON array")
        sources = []
    if not isinstance(evidence, list):
        err("data/evidence.json", "top-level must be a JSON array")
        evidence = []

    # 2. Sources validation
    source_map: dict[str, dict] = {}
    duplicate_source_ids = 0
    doi_errors = 0
    for idx, src in enumerate(sources):
        if not isinstance(src, dict):
            err(f"data/sources.json[{idx}]", "record must be an object")
            continue
        sid = src.get("source_id")
        if not isinstance(sid, str) or not re.fullmatch(r"S-\d{3}", sid):
            err(f"sources[{idx}]", f"invalid source_id: {sid!r}")
            continue
        if sid in source_map:
            duplicate_source_ids += 1
            err(sid, "duplicate source_id")
        source_map[sid] = src
        for field in SOURCE_REQUIRED:
            if field not in src:
                err(sid, f"missing required field {field}")
        authors = src.get("authors")
        if not isinstance(authors, list) or not authors or not all(isinstance(a, str) and a.strip() for a in authors):
            err(sid, "authors must be a non-empty list of strings")
        year = src.get("publication_year")
        if not isinstance(year, int) or isinstance(year, bool) or not (1900 <= year <= 2100):
            err(sid, "publication_year must be an integer 1900..2100")
        doi = src.get("doi")
        if not isinstance(doi, str) or not DOI_RE.match(doi):
            doi_errors += 1
            err(sid, f"invalid DOI format: {doi!r}")
        if src.get("source_type") not in VALID_SOURCE_TYPE:
            err(sid, f"invalid source_type: {src.get('source_type')!r}")
        if not isinstance(src.get("full_text_verified"), bool):
            err(sid, "full_text_verified must be boolean")
        for field in ("title", "zotero_item_key", "notes"):
            if not isinstance(src.get(field), str):
                err(sid, f"{field} must be string")
        if src.get("full_text_verified") and not (isinstance(src.get("pdf_attachment_key"), str) and src["pdf_attachment_key"].strip()):
            err(sid, "full_text_verified=true requires a non-empty pdf_attachment_key")

    # 3. Evidence validation
    seen_eids: dict[str, int] = {}
    duplicate_evidence_ids = 0
    missing_source = 0
    missing_page = 0
    missing_original_context = 0
    missing_unit = 0
    missing_conditions = 0
    invalid_schema = 0
    rejected_missing_reason = 0
    verified = pending = rejected = 0

    for idx, ev in enumerate(evidence):
        if not isinstance(ev, dict):
            invalid_schema += 1
            err(f"evidence[{idx}]", "record must be an object")
            continue
        eid = ev.get("evidence_id")
        if not isinstance(eid, str) or not re.fullmatch(r"E-\d{3}", eid):
            invalid_schema += 1
            err(f"evidence[{idx}]", f"invalid evidence_id: {eid!r}")
            continue
        if eid in seen_eids:
            duplicate_evidence_ids += 1
            err(eid, "duplicate evidence_id")
        seen_eids[eid] = idx
        for field in EVIDENCE_REQUIRED:
            if field not in ev:
                invalid_schema += 1
                err(eid, f"missing required field {field}")
        status = ev.get("verification_status")
        if status not in VALID_STATUS:
            invalid_schema += 1
            err(eid, f"invalid verification_status: {status!r}")
        confidence = ev.get("confidence")
        if confidence not in VALID_CONFIDENCE:
            invalid_schema += 1
            err(eid, f"invalid confidence: {confidence!r}")
        if ev.get("source_type") not in VALID_SOURCE_TYPE:
            invalid_schema += 1
            err(eid, f"invalid source_type: {ev.get('source_type')!r}")
        basis = ev.get("evidence_basis")
        if basis not in VALID_EVIDENCE_BASIS:
            invalid_schema += 1
            err(eid, f"invalid evidence_basis: {basis!r}")
        if not isinstance(ev.get("independent_source_verified"), bool):
            invalid_schema += 1
            err(eid, "independent_source_verified must be boolean")
        if not isinstance(ev.get("usage_scope"), str) or not ev.get("usage_scope", "").strip():
            invalid_schema += 1
            err(eid, "usage_scope must be a non-empty string")
        if basis == "mixed":
            comps = ev.get("components")
            if not isinstance(comps, list) or not comps:
                invalid_schema += 1
                err(eid, "mixed evidence requires non-empty components")
            else:
                for ci, comp in enumerate(comps):
                    where = f"{eid}.components[{ci}]"
                    if not isinstance(comp, dict):
                        invalid_schema += 1
                        err(where, "component must be an object")
                        continue
                    for cf in ("component_id", "statement", "basis", "independent_source_verified", "source_location"):
                        if cf not in comp:
                            invalid_schema += 1
                            err(where, f"missing {cf}")
                    if comp.get("basis") not in VALID_COMPONENT_BASIS:
                        invalid_schema += 1
                        err(where, f"invalid component basis: {comp.get('basis')!r}")
                    if not isinstance(comp.get("independent_source_verified"), bool):
                        invalid_schema += 1
                        err(where, "independent_source_verified must be boolean")
                    if comp.get("basis") in {"cited_literature_value", "author_interpretation"} and comp.get("independent_source_verified") is True:
                        invalid_schema += 1
                        err(where, f"{comp.get('basis')} must not claim independent_source_verified=true")
                    loc = comp.get("source_location")
                    if not isinstance(loc, dict):
                        invalid_schema += 1
                        err(where, "source_location must be an object")
                    else:
                        problems = validate_location(loc, where)
                        if problems:
                            invalid_schema += len(problems)
                            for problem in problems:
                                err(where, problem)
        if "source_locations" in ev:
            locs = ev.get("source_locations")
            if not isinstance(locs, list) or not locs:
                invalid_schema += 1
                err(eid, "source_locations must be a non-empty array when present")
            else:
                for li, loc in enumerate(locs):
                    if not isinstance(loc, dict):
                        invalid_schema += 1
                        err(f"{eid}.source_locations[{li}]", "location must be an object")
                    else:
                        where = f"{eid}.source_locations[{li}]"
                        problems = validate_location(loc, where)
                        if problems:
                            invalid_schema += len(problems)
                            for problem in problems:
                                err(where, problem)
        if not isinstance(ev.get("planned_script_line"), list):
            invalid_schema += 1
            err(eid, "planned_script_line must be an array")

        sid = ev.get("source_id")
        src = source_map.get(sid) if isinstance(sid, str) else None
        if src is None:
            missing_source += 1
            err(eid, f"source_id not found: {sid!r}")
        elif status == "verified" and src.get("full_text_verified") is not True:
            invalid_schema += 1
            err(eid, f"verified evidence cites source {sid} with full_text_verified=false")

        page = ev.get("pdf_page")
        if not isinstance(page, int) or isinstance(page, bool) or page <= 0:
            missing_page += 1
            err(eid, f"pdf_page must be positive integer, got {page!r}")

        if status == "verified" or status == "pending" or status == "rejected":
            pass

        if status == "verified":
            verified += 1
            ctx = ev.get("original_context")
            if not isinstance(ctx, str) or len(ctx.strip()) < 20:
                missing_original_context += 1
                err(eid, "verified evidence requires original_context (>=20 chars)")
            for field in ("printed_page", "figure_or_table", "claim", "topic"):
                if not isinstance(ev.get(field), str) or not ev.get(field, "").strip():
                    invalid_schema += 1
                    err(eid, f"verified evidence missing {field}")
        elif status == "pending":
            pending += 1
        elif status == "rejected":
            rejected += 1
            reason = ev.get("rejection_reason")
            if not isinstance(reason, str) or len(reason.strip()) < 10:
                rejected_missing_reason += 1
                err(eid, "rejected evidence requires rejection_reason")
            note = ev.get("notes")
            if not isinstance(note, str) or not note.strip():
                invalid_schema += 1
                err(eid, "rejected evidence should keep notes")
            rejected_object = ev.get("rejected_object")
            if rejected_object not in {"inference_not_statement", "statement", "value", "scope"}:
                invalid_schema += 1
                err(eid, f"invalid or missing rejected_object: {rejected_object!r}")
            if rejected_object == "inference_not_statement":
                if ev.get("source_statement_verified") is not True:
                    invalid_schema += 1
                    err(eid, "rejected inference must explicitly mark source_statement_verified=true")
                refs = ev.get("review_references")
                if not isinstance(refs, list) or not refs:
                    invalid_schema += 1
                    err(eid, "rejected inference must record review_references")
                else:
                    for ri, ref in enumerate(refs):
                        where = f"{eid}.review_references[{ri}]"
                        if not isinstance(ref, dict):
                            invalid_schema += 1
                            err(where, "reference must be an object")
                            continue
                        if not isinstance(ref.get("ref_number"), int) or isinstance(ref.get("ref_number"), bool):
                            invalid_schema += 1
                            err(where, "ref_number must be integer")
                        for field in ("citation", "doi"):
                            if not isinstance(ref.get(field), str) or not ref.get(field, "").strip():
                                invalid_schema += 1
                                err(where, f"missing {field}")
                        if not isinstance(ref.get("in_zotero"), bool):
                            invalid_schema += 1
                            err(where, "in_zotero must be boolean")

        # Numeric evidence must have unit and conditions.
        value = ev.get("value")
        is_numeric = (
            isinstance(value, (int, float)) and not isinstance(value, bool)
        ) or (isinstance(value, str) and bool(re.search(r"\d", value)))
        if is_numeric:
            unit = ev.get("unit")
            cond = ev.get("conditions")
            if not isinstance(unit, str) or not unit.strip():
                missing_unit += 1
                err(eid, f"numeric evidence missing unit (value={value!r})")
            if not isinstance(cond, str) or not cond.strip():
                missing_conditions += 1
                err(eid, f"numeric evidence missing conditions (value={value!r})")

    # 4. Content brief checks
    brief_text = ""
    if not CONTENT_BRIEF_PATH.exists():
        invalid_schema += 1
        err("docs/01-content-brief.md", "file missing")
    else:
        brief_text = CONTENT_BRIEF_PATH.read_text(encoding="utf-8")

    brief_refs = sorted(set(EID_RE.findall(brief_text)))
    brief_ref_violations = 0
    ev_map = {ev.get("evidence_id"): ev for ev in evidence if isinstance(ev, dict)}
    for ref in brief_refs:
        ev = ev_map.get(ref)
        if ev is None:
            brief_ref_violations += 1
            err("content-brief", f"references unknown evidence {ref}")
        elif ev.get("verification_status") != "verified":
            brief_ref_violations += 1
            err("content-brief", f"references non-verified evidence {ref} (status={ev.get('verification_status')})")

    # Parse claims table rows like: | C1 | claim text | E-001, E-002 |
    claim_rows = []
    for line in brief_text.splitlines():
        m = re.match(r"^\|\s*(C\d+)\s*\|", line)
        if m:
            claim_rows.append((m.group(1), line))
    if not (6 <= len(claim_rows) <= 8):
        invalid_schema += 1
        err("content-brief", f"claims table must have 6-8 rows, found {len(claim_rows)}")
    for cid, line in claim_rows:
        refs = EID_RE.findall(line)
        if not refs:
            brief_ref_violations += 1
            err("content-brief", f"claim {cid} has no evidence_ids")
        for ref in refs:
            ev = ev_map.get(ref)
            if ev is None:
                brief_ref_violations += 1
                err("content-brief", f"claim {cid} references unknown evidence {ref}")
            elif ev.get("verification_status") != "verified":
                brief_ref_violations += 1
                err("content-brief", f"claim {cid} references non-verified evidence {ref}")

    # Also flag any pending/rejected ID tokens in the brief outside claims.
    for line_no, line in enumerate(brief_text.splitlines(), 1):
        for ref in set(EID_RE.findall(line)):
            ev = ev_map.get(ref)
            if ev is None:
                invalid_schema += 1
                err("content-brief", f"line {line_no}: references unknown evidence {ref}")
            elif ev.get("verification_status") == "pending":
                brief_ref_violations += 1
                err("content-brief", f"line {line_no}: pending evidence {ref} may not enter content brief")
            elif ev.get("verification_status") == "rejected":
                brief_ref_violations += 1
                err("content-brief", f"line {line_no}: rejected evidence {ref} may not enter content brief")

    # 5. Chemistry terminology mapping checks
    chemistry_errors = 0
    mapping_proof = {sp: False for sp in SPECIES}
    # Split into clauses / table cells so a valence word for one species does not
    # leak onto another species on the same line. Then require the valence word to
    # sit within a +-24 char window around the species symbol.
    for path in CHEMISTRY_DOCS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), 1):
            clauses = re.split(r"[|；;。]", line)
            for clause in clauses:
                for species, cfg in SPECIES.items():
                    start = 0
                    while True:
                        pos = clause.find(species, start)
                        if pos < 0:
                            break
                        win = clause[max(0, pos - 24): pos + len(species) + 24]
                        correct_in_win = cfg["correct"] in win
                        wrong_hits = [w for w in cfg["wrong"] if w in win]
                        if wrong_hits and not correct_in_win:
                            chemistry_errors += 1
                            err(
                                f"{path.relative_to(ROOT)}:{line_no}",
                                f"chemistry mapping error near {species}: contains {wrong_hits} but not '{cfg['correct']}' in clause: {clause.strip()!r}",
                            )
                        if correct_in_win:
                            mapping_proof[species] = True
                        start = pos + len(species)
    for species, ok in mapping_proof.items():
        if not ok:
            chemistry_errors += 1
            err("chemistry-map", f"no correct mapping found for {species} -> {SPECIES[species]['correct']}")

    # 6. Report and print
    claim_evidence_ids: set[str] = set()
    for _cid, line in claim_rows:
        claim_evidence_ids.update(EID_RE.findall(line))
    claim_referenced_verified = sum(
        1 for ref in claim_evidence_ids if ev_map.get(ref, {}).get("verification_status") == "verified"
    )
    usable_for_content = claim_referenced_verified
    unused_verified = verified - claim_referenced_verified
    stats = {
        "sources": len(sources),
        "sources_full_text_verified": sum(1 for s in sources if isinstance(s, dict) and s.get("full_text_verified") is True),
        "evidence_total": len(evidence),
        "verified_total": verified,
        "pending_total": pending,
        "rejected_total": rejected,
        "claim_referenced_verified": claim_referenced_verified,
        "usable_for_content": usable_for_content,
        "unused_verified": unused_verified,
        "rejected_excluded": rejected,
        "missing_source": missing_source,
        "missing_page": missing_page,
        "missing_original_context": missing_original_context,
        "missing_unit": missing_unit,
        "missing_conditions": missing_conditions,
        "invalid_schema": invalid_schema + duplicate_source_ids + duplicate_evidence_ids,
        "duplicate_source_ids": duplicate_source_ids,
        "duplicate_evidence_ids": duplicate_evidence_ids,
        "doi_errors": doi_errors,
        "rejected_missing_reason": rejected_missing_reason,
        "content_brief_refs": len(brief_refs),
        "content_brief_claims": len(claim_rows),
        "content_brief_ref_violations": brief_ref_violations,
        "chemistry_mapping_errors": chemistry_errors,
    }
    # M1 pass thresholds (per task):
    # usable verified >= 8; pending in content brief = 0; rejected in brief = 0;
    # numeric missing unit/conditions = 0; verified missing page/original = 0;
    # missing source = 0; duplicate ids = 0; chemistry errors = 0; schema errors = 0.
    threshold_errors = []
    if usable_for_content < 8:
        threshold_errors.append(f"usable verified evidence {usable_for_content} < 8")
    if brief_ref_violations:
        threshold_errors.append(f"content brief violations {brief_ref_violations}")
    if missing_source or missing_page or missing_original_context or missing_unit or missing_conditions:
        threshold_errors.append("missing required evidence fields")
    if invalid_schema or duplicate_source_ids or duplicate_evidence_ids or doi_errors or rejected_missing_reason:
        threshold_errors.append("schema/DOI/duplicate/rejected-reason errors")
    if chemistry_errors:
        threshold_errors.append(f"chemistry mapping errors {chemistry_errors}")

    if errors or threshold_errors:
        print("FAIL")
        print(f"errors={len(errors) + len(threshold_errors)}")
        for key, val in stats.items():
            print(f"{key}={val}")
        for e in errors:
            print(f"ERROR {e}")
        for e in threshold_errors:
            print(f"THRESHOLD {e}")
        return 1

    print("PASS")
    for key, val in stats.items():
        print(f"{key}={val}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
