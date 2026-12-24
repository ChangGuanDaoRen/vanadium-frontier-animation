#!/usr/bin/env python3
"""M2 script validator.

Checks data/script.json, data/pronunciation.json and their links to
data/evidence.json / docs/01-content-brief.md.
Standard library only. Exit 0 on PASS, 1 on FAIL.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = ROOT / "data" / "script.json"
PRON_PATH = ROOT / "data" / "pronunciation.json"
EVIDENCE_PATH = ROOT / "data" / "evidence.json"
BRIEF_PATH = ROOT / "docs" / "01-content-brief.md"
NARRATION_DOC_PATH = ROOT / "docs" / "05-narration-script.md"

EID_RE = re.compile(r"\bE-\d{3}\b")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
FORMULA_RE = re.compile(r"VO₂⁺|VO²⁺|V³⁺|V²⁺")
UNICODE_SCRIPT_RE = re.compile(r"[₀-₉⁰-⁹⁺⁻]")
UNIT_RE = re.compile(r"Å|µm|Ω|cm²|mA|WAXS|Nafion|NPBI|CE|EE|×10|%")

VALID_SECTIONS = {"hook", "context", "problem", "solution", "mechanism", "result", "boundary"}

CONTEXT_REQUIREMENTS = {
    "L01": [("E-001", "energy is stored in the electrolyte")],
    "L04": [("E-003", "prevent the vanadium ions from cross-mixing"), ("E-003", "proton conduction to maintain charge balance")],
    "L05": [("E-006", "somewhat correlated"), ("E-006", "often accompanied with increased vanadium ion permeation")],
    "L07": [("E-008", "pore size of ~3.6 Å")],
    "L08": [("E-008", "hydrated vanadium ions (> 8.1 Å)"), ("E-010", "hydrated protons (4.12 Å)")],
    "L09": [("E-010", "ultralow thickness"), ("E-010", "highly hydrophilic")],
    "L10": [("E-009", "2.28 × 10⁻⁷"), ("E-009", "6.01 × 10⁻⁵")],
    "L11": [("E-011", "0.015"), ("E-011", "0.08")],
    "L12": [("E-012", "98.57"), ("E-012", "81.72"), ("E-012", "500 cycles")],
    "L13": [("E-012", "单电池"), ("E-010", "作者解释")],
}


def ev_text(ev: dict) -> str:
    return json.dumps(ev, ensure_ascii=False)


def fail(errors: list[str], stats: dict) -> int:
    print("FAIL")
    print(f"errors={len(errors)}")
    for key, value in stats.items():
        print(f"{key}={value}")
    for error in errors:
        print(f"ERROR {error}")
    return 1


def main() -> int:
    errors: list[str] = []
    stats: dict[str, object] = {}

    def err(where: str, message: str) -> None:
        errors.append(f"{where}: {message}")

    # 1. JSON parse
    try:
        script = json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("FAIL")
        print(f"data/script.json: JSON parse error: {exc}")
        return 1
    try:
        pron = json.loads(PRON_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("FAIL")
        print(f"data/pronunciation.json: JSON parse error: {exc}")
        return 1
    try:
        evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("FAIL")
        print(f"data/evidence.json: JSON parse error: {exc}")
        return 1

    if not isinstance(script, dict):
        print("FAIL")
        print("data/script.json: top-level must be an object")
        return 1
    if not isinstance(pron, list):
        print("FAIL")
        print("data/pronunciation.json: top-level must be an array")
        return 1
    if not isinstance(evidence, list):
        print("FAIL")
        print("data/evidence.json: top-level must be an array")
        return 1

    ev_map = {e.get("evidence_id"): e for e in evidence if isinstance(e, dict)}

    # 2. Top-level script fields
    ALLOWED_STATUSES = ("pending_user_approval", "approved_via_user_delegation", "frozen")
    if script.get("script_version") != "v004":
        err("script", f"script_version expected v004, got {script.get('script_version')!r}")
    approval_status = script.get("proposal_status")
    if approval_status not in ALLOWED_STATUSES:
        err("script", f"proposal_status must be one of {ALLOWED_STATUSES}, got {approval_status!r}")
    if approval_status == "approved_via_user_delegation":
        if script.get("decision_source") != "user_delegated_recommendation":
            err("script", "decision_source must be user_delegated_recommendation when approved_via_user_delegation")
        if not isinstance(script.get("decision_record"), str) or not script.get("decision_record"):
            err("script", "decision_record must name the decision record document")
    if script.get("assumed_topic") != "direction_A":
        err("script", "assumed_topic must be direction_A")
    if script.get("target_duration_sec") != 90:
        err("script", f"target_duration_sec expected 90, got {script.get('target_duration_sec')!r}")
    if script.get("target_duration_status") != "proposed":
        err("script", "target_duration_status must remain proposed (D2 not approved)")
    if script.get("fps") != 30:
        err("script", f"fps expected 30, got {script.get('fps')!r}")

    lines = script.get("lines")
    if not isinstance(lines, list):
        print("FAIL")
        print("script.lines must be an array")
        return 1
    if not (10 <= len(lines) <= 14):
        err("script", f"line count must be 10-14, got {len(lines)}")

    # 3. Per-line checks
    seen: set[str] = set()
    factual_lines = 0
    factual_with_evidence = 0
    used_evidence_ids: set[str] = set()
    total_chars = 0
    total_speech = 0.0
    formula_errors = 0
    unit_errors = 0
    invalid_evidence_refs = 0
    rejected_refs = 0
    pending_refs = 0
    not_in_brief_refs = 0
    subtitle_errors = 0
    derived_value_errors = 0
    quality_rule_errors = 0
    order_values: list[int] = []

    # Parse content brief claim table references (the content baseline).
    brief_text = BRIEF_PATH.read_text(encoding="utf-8") if BRIEF_PATH.exists() else ""
    brief_claim_refs: set[str] = set()
    for line in brief_text.splitlines():
        if re.match(r"^\|\s*C\d+\s*\|", line):
            brief_claim_refs.update(EID_RE.findall(line))

    for idx, line in enumerate(lines):
        where = f"lines[{idx}]"
        if not isinstance(line, dict):
            err(where, "line must be an object")
            continue
        lid = line.get("line_id")
        if not isinstance(lid, str) or not re.fullmatch(r"L\d{2}", lid):
            err(where, f"invalid line_id: {lid!r}")
            continue
        if lid in seen:
            err(lid, "duplicate line_id")
        seen.add(lid)

        order = line.get("order")
        if not isinstance(order, int) or isinstance(order, bool):
            err(lid, f"order must be integer, got {order!r}")
        else:
            order_values.append(order)
        if line.get("section_id") not in VALID_SECTIONS:
            err(lid, f"invalid section_id: {line.get('section_id')!r}")
        for field in ("display_text", "tts_text", "subtitle_text", "purpose", "visual_intent"):
            if not isinstance(line.get(field), str) or not line.get(field, "").strip():
                err(lid, f"missing {field}")
        for field in ("evidence_ids", "pronunciation_notes"):
            if not isinstance(line.get(field), list):
                err(lid, f"{field} must be an array")
        line_status = line.get("status")
        expected_line_status = "draft" if approval_status == "pending_user_approval" else approval_status
        if not isinstance(line_status, str) or line_status != expected_line_status:
            err(lid, f"status must be {expected_line_status!r} to match proposal_status {approval_status!r}, got {line_status!r}")

        display = line.get("display_text", "")
        tts = line.get("tts_text", "")
        subtitle = line.get("subtitle_text", "")
        eids = line.get("evidence_ids", [])
        if not isinstance(eids, list):
            eids = []

        # Factual line evidence
        factual = line.get("factual") is True
        if factual:
            factual_lines += 1
            if eids:
                factual_with_evidence += 1
            else:
                err(lid, "factual line must have evidence_ids")
        for eid in eids:
            if not isinstance(eid, str) or eid not in ev_map:
                invalid_evidence_refs += 1
                err(lid, f"unknown evidence_id {eid!r}")
                continue
            used_evidence_ids.add(eid)
            status = ev_map[eid].get("verification_status")
            if status == "rejected":
                rejected_refs += 1
                err(lid, f"rejected evidence {eid} may not appear in script")
            elif status == "pending":
                pending_refs += 1
                err(lid, f"pending evidence {eid} may not appear in script")
            elif status != "verified":
                err(lid, f"evidence {eid} has invalid status {status!r}")
            if eid not in brief_claim_refs:
                not_in_brief_refs += 1
                err(lid, f"evidence {eid} is not referenced by any content-brief claim")

        # 3.1 Context checks: each key line must cite evidence whose text contains the quoted fact.
        for req_eid, needle in CONTEXT_REQUIREMENTS.get(lid, []):
            if req_eid not in eids:
                quality_rule_errors += 1
                err(lid, f"must cite {req_eid} for context check {needle!r}")
            elif needle not in ev_text(ev_map[req_eid]):
                quality_rule_errors += 1
                err(lid, f"evidence {req_eid} context missing {needle!r}")

        # 3.2 Derived-value checks: numerator/denominator/computed_value must agree and cite script evidence.
        derived = line.get("derived_values", [])
        if not isinstance(derived, list):
            derived_value_errors += 1
            err(lid, "derived_values must be an array when present")
            derived = []
        for di, dv in enumerate(derived):
            where = f"{lid}.derived_values[{di}]"
            if not isinstance(dv, dict):
                derived_value_errors += 1
                err(where, "derived value must be an object")
                continue
            for field in ("name", "formula", "numerator", "denominator", "computed_value", "rounded_display", "source_evidence_ids", "note"):
                if field not in dv:
                    derived_value_errors += 1
                    err(where, f"missing {field}")
            try:
                num = float(dv.get("numerator"))
                den = float(dv.get("denominator"))
                comp = float(dv.get("computed_value"))
                if den == 0 or abs(num / den - comp) > 0.01:
                    derived_value_errors += 1
                    err(where, f"computed_value {comp} does not match {num}/{den}")
            except (TypeError, ValueError):
                derived_value_errors += 1
                err(where, "numerator/denominator/computed_value must be numeric")
            src_ids = dv.get("source_evidence_ids")
            if not isinstance(src_ids, list) or not set(src_ids).issubset(set(eids)):
                derived_value_errors += 1
                err(where, "source_evidence_ids must be a subset of line evidence_ids")

        # 3.3 Specific narration-quality checks from M2.1 review.
        def check(cond: bool, msg: str) -> None:
            nonlocal quality_rule_errors
            if not cond:
                quality_rule_errors += 1
                err(lid, msg)

        if lid == "L04":
            for needle in ("抑制", "质子", "电荷平衡"):
                check(needle in tts, f"L04 tts_text must contain {needle!r}")
        if lid == "L05":
            check(any(w in tts for w in ("往往", "通常", "可能")), "L05 must hedge the trade-off (往往/通常/可能)")
            check(not any(w in tts for w in ("必然", "一定", "总是")), "L05 must not use absolute wording")
            check("越" not in tts, "L05 must not use strict 越...越... proportionality")
            check(not any(w in tts for w in ("挡住", "阻断", "完全挡住")), "L05 must not describe the membrane as completely blocking vanadium ions")
            check("抑制钒离子交叉" in tts, "L05 tts_text must use 抑制钒离子交叉, consistent with L04")
            check("保持质子传导" in tts, "L05 tts_text must contain 保持质子传导")
        if lid == "L06":
            check("刚性含萘聚苯并咪唑" in tts, "L06 tts_text must spell out rigid naphthalene-containing polybenzimidazole")
            check("刚性含萘聚苯并咪唑" in display, "L06 display_text must give the Chinese full name")
        if lid == "L08":
            for needle in ("3.6", "8.1", "4.12", "1.4", "转引", "WAXS"):
                check(needle in display, f"L08 display_text must contain {needle!r}")
            check("<" not in display, "L08 display_text must not use ambiguous < comparisons")
            check("转引" in tts, "L08 tts_text must state that the hydrated-ion sizes are cited values (转引)")
            check("转引的水合离子尺寸" in tts, "L08 tts_text must place 转引 on the hydrated-ion sizes")
            check("水合离子" in tts, "L08 tts_text must name the hydrated ions")
            check("都大于" in tts, "L08 tts_text must state both hydrated ions are larger")
            check("三点六埃" in tts, "L08 tts_text must restate the 3.6 Å dense pore size")
            check("一点四微米" in tts, "L08 tts_text must state the 1.4 µm membrane thickness")
            check("致密孔" in tts, "L08 tts_text must refer to the dense-structure pores")
            check(not any(w in tts for w in ("挡住", "筛")), "L08 tts_text must not describe a simple sieving mechanism")
        if lid == "L09":
            check("作者" in tts, "L09 must attribute the explanation to the authors")
            check("亲水性" in tts, "L09 tts_text must mention hydrophilicity")
            check("超薄" in tts and "膜厚" in tts, "L09 tts_text must mention ultralow membrane thickness")
            check("有助于" in tts, "L09 tts_text must keep the hedged wording 有助于")
        if lid == "L10":
            for needle in ("2.28", "6.01", "VO²⁺", "Nafion 212", "264"):
                check(needle in display, f"L10 display_text must contain {needle!r}")
            check("二百六十四" in tts, "L10 tts_text must state the ~264x comparison")
        if lid == "L11":
            for needle in ("0.015", "0.08", "Nafion 212", "1/5"):
                check(needle in display, f"L11 display_text must contain {needle!r}")
        if lid == "L12":
            for needle in ("200 mA/cm²", "98.57", "81.72", "500"):
                check(needle in display, f"L12 display_text must contain {needle!r}")
        if lid == "L13":
            for needle in ("单电池", "电堆", "长期"):
                check(needle in tts, f"L13 tts_text must contain {needle!r}")
            check("机制" in display, "L13 display_text must mention the mechanism interpretation")

        # TTS must not contain raw formulas/units
        if FORMULA_RE.search(tts) or UNICODE_SCRIPT_RE.search(tts):
            formula_errors += 1
            err(lid, f"tts_text contains raw chemical formula/superscript: {tts!r}")
        if UNIT_RE.search(tts):
            unit_errors += 1
            err(lid, f"tts_text contains raw unit/abbreviation: {tts!r}")

        # Character / duration calculation
        c = len(CJK_RE.findall(tts))
        total_chars += c
        speech = c / 3.7
        total_speech += speech
        if not isinstance(line.get("char_count"), int) or line.get("char_count") != c:
            err(lid, f"char_count must be {c} (computed from tts_text)")
        if not isinstance(line.get("est_seconds"), (int, float)) or abs(float(line.get("est_seconds")) - speech) > 0.02:
            err(lid, f"est_seconds must be {speech:.2f}")

        # Numeric facts in tts/display need evidence that carries numeric conditions.
        # Years (e.g. "2025 年") are publication metadata, not measurement values.
        tts_without_years = re.sub(r"(19|20)\d{2}\s*年", "", tts)
        if re.search(r"\d", tts_without_years):
            if not eids:
                err(lid, "numeric tts_text without evidence_ids")
            else:
                for eid in eids:
                    ev = ev_map.get(eid)
                    if ev is None:
                        continue
                    ev_value = ev.get("value")
                    ev_numeric = (isinstance(ev_value, (int, float)) and not isinstance(ev_value, bool)) or (
                        isinstance(ev_value, str) and bool(re.search(r"\d", ev_value))
                    )
                    if ev_numeric:
                        cond = ev.get("conditions", "")
                        if not isinstance(cond, str) or not cond.strip():
                            err(lid, f"numeric line cites numeric evidence {eid} without conditions")
        if c < 10 or c > 40:
            err(lid, f"Chinese character count {c} outside 10-40")

        # Subtitle readability
        sub_lines = [x.strip() for x in subtitle.splitlines() if x.strip()]
        if len(sub_lines) > 2:
            subtitle_errors += 1
            err(lid, f"subtitle has {len(sub_lines)} lines, max 2")
        for sub in sub_lines:
            sc = len(CJK_RE.findall(sub))
            if sc > 28:
                subtitle_errors += 1
                err(lid, f"subtitle line has {sc} Chinese chars, max 28: {sub!r}")
        if speech < 1.0:
            subtitle_errors += 1
            err(lid, f"line display duration {speech:.2f}s < 1.0s")

        # Chemical mapping: if a display line contains a species, make the TTS
        # state the corresponding valence when that line is meant to explain it.
        # (General hook lines may show formulas without spelling them out.)
        if "VO₂⁺" in display and "五价" not in tts and "VO₂⁺" not in tts:
            # allow general L02 which says "同一种钒改变氧化态" and does not
            # enumerate species; require mapping only when tts mentions a valence.
            pass
        if "VO₂⁺" in display and "四价" in tts and "五价" not in tts:
            err(lid, "VO₂⁺ display with four-valence TTS mapping")
        if "VO²⁺" in display and "五价" in tts and "四价" not in tts:
            err(lid, "VO²⁺ display with five-valence TTS mapping")

    if order_values != list(range(1, len(lines) + 1)):
        err("script", f"order values must be contiguous 1..{len(lines)}, got {order_values}")

    # 4. Pronunciation table
    if not isinstance(pron, list) or not pron:
        err("pronunciation", "must be a non-empty array")
    else:
        seen_terms: set[str] = set()
        term_map: dict[str, dict] = {}
        for idx, term in enumerate(pron):
            where = f"pronunciation[{idx}]"
            if not isinstance(term, dict):
                err(where, "term must be an object")
                continue
            tid = term.get("term_id")
            if not isinstance(tid, str) or not tid.startswith("T-"):
                err(where, f"invalid term_id {tid!r}")
                continue
            if tid in seen_terms:
                err(tid, "duplicate term_id")
            seen_terms.add(tid)
            term_map[tid] = term
            for field in ("display_form", "tts_form", "pronunciation", "usage_context", "notes"):
                if not isinstance(term.get(field), str) or not term.get(field, "").strip():
                    err(tid, f"missing {field}")
            spoken = term.get("spoken_in_audio")
            if not isinstance(spoken, bool):
                err(tid, "spoken_in_audio must be boolean")
            if spoken is True:
                if term.get("tts_verification_status") != "pending_audio_test":
                    err(tid, "spoken term must stay pending_audio_test until human listening review")
                if term.get("audio_review_status") != "human_review_required":
                    err(tid, "spoken term must have audio_review_status=human_review_required (no ASR/human listening done)")
                if not isinstance(term.get("spoken_rendering"), str) or not term.get("spoken_rendering").strip():
                    err(tid, "spoken term must describe spoken_rendering")
            else:
                if term.get("tts_verification_status") != "not_spoken":
                    err(tid, "display-only term must have tts_verification_status=not_spoken")
                if term.get("audio_review_status") != "not_applicable_display_only":
                    err(tid, "display-only term must have audio_review_status=not_applicable_display_only")
            for field in ("related_line_ids", "related_evidence_ids"):
                if not isinstance(term.get(field), list):
                    err(tid, f"{field} must be an array")
            for lid in term.get("related_line_ids", []):
                if lid not in seen:
                    err(tid, f"unknown related_line_id {lid!r}")
            for eid in term.get("related_evidence_ids", []):
                if eid not in ev_map:
                    err(tid, f"unknown related_evidence_id {eid!r}")

        required_terms = {
            "VO₂⁺": "五价",
            "VO²⁺": "四价",
            "V³⁺": "三价",
            "V²⁺": "二价",
            "NPBI": "刚性含萘聚苯并咪唑",
            "Nafion 212": "纳菲昂二一二",
            "WAXS": "宽角 X 射线散射",
            "Å": "埃",
            "µm": "微米",
            "Ω·cm²": "欧姆平方厘米",
            "mA/cm²": "毫安每平方厘米",
            "cm²/h": "平方厘米每小时",
        }
        for display_form, valence in required_terms.items():
            matches = [t for t in pron if isinstance(t, dict) and t.get("display_form") == display_form]
            if not matches:
                err("pronunciation", f"missing term {display_form}")
            elif valence not in matches[0].get("tts_form", ""):
                err("pronunciation", f"{display_form} tts_form must contain {valence}: {matches[0].get('tts_form')!r}")

    # 5. Recompute totals and compare declared values
    computed_speech = round(total_speech, 2)
    computed_total = round(total_speech + (len(lines) - 1) * 0.25 + 1.6, 2)
    declared_speech = script.get("estimated_total_speech_sec")
    declared_total = script.get("estimated_total_duration_sec")
    if not isinstance(declared_speech, (int, float)) or abs(float(declared_speech) - computed_speech) > 0.05:
        err("script", f"estimated_total_speech_sec must be {computed_speech}, got {declared_speech!r}")
    if not isinstance(declared_total, (int, float)) or abs(float(declared_total) - computed_total) > 0.05:
        err("script", f"estimated_total_duration_sec must be {computed_total}, got {declared_total!r}")

    duration_budget = "PASS" if 85 <= computed_total <= 95 else "FAIL"
    if duration_budget == "FAIL":
        err("script", f"estimated total duration {computed_total}s outside 85-95s")
    duration_target = "PASS" if 89 <= computed_total <= 92 else "OUT_OF_TARGET"

    # 5.1 Narration doc must mirror the JSON table (line id, tts_text, display_text).
    doc_text = NARRATION_DOC_PATH.read_text(encoding="utf-8") if NARRATION_DOC_PATH.exists() else ""
    if not doc_text:
        err("docs/05-narration-script.md", "file missing or empty")
    else:
        for line in lines:
            if not isinstance(line, dict):
                continue
            lid = line.get("line_id")
            row = next((row for row in doc_text.splitlines() if row.startswith(f"| {lid} |")), None)
            if row is None:
                err("docs/05-narration-script.md", f"missing table row for {lid}")
                continue
            for field in ("tts_text", "display_text"):
                value = line.get(field, "")
                if value and value not in row:
                    err("docs/05-narration-script.md", f"{lid} table row does not contain {field}")

    section_seconds: dict[str, float] = {}
    section_order: list[str] = []
    for line in lines:
        if not isinstance(line, dict):
            continue
        sec = line.get("section_id")
        if sec not in section_seconds:
            section_seconds[sec] = 0.0
            section_order.append(sec)
        section_seconds[sec] += float(line.get("est_seconds", 0) or 0)
    section_summary = " ".join(
        f"{sec}={section_seconds[sec]:.2f}s({section_seconds[sec] / computed_speech * 100:.1f}%)"
        for sec in section_order
    ) if computed_speech else ""

    stats = {
        "script_version": script.get("script_version"),
        "lines": len(lines),
        "total_chars": total_chars,
        "section_seconds": section_summary,
        "factual_lines": factual_lines,
        "factual_lines_with_evidence": factual_with_evidence,
        "evidence_coverage": f"{(factual_with_evidence / factual_lines * 100):.0f}%" if factual_lines else "n/a",
        "unique_evidence_ids": len(used_evidence_ids),
        "formula_errors": formula_errors,
        "unit_errors": unit_errors,
        "derived_value_errors": derived_value_errors,
        "specific_rule_errors": quality_rule_errors,
        "invalid_evidence_refs": invalid_evidence_refs,
        "rejected_evidence_refs": rejected_refs,
        "pending_evidence_refs": pending_refs,
        "evidence_not_in_content_brief": not_in_brief_refs,
        "subtitle_errors": subtitle_errors,
        "estimated_speech_duration": f"{computed_speech:.2f}s",
        "estimated_total_duration": f"{computed_total:.2f}s",
        "duration_budget": duration_budget,
        "duration_target_89_92": duration_target,
    }

    if errors:
        return fail(errors, stats)

    print("PASS")
    for key, value in stats.items():
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
