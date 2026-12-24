#!/usr/bin/env python3
"""check_storyboard.py: verify data/storyboard.json against timeline, script and evidence.

Checks:
- shot ids unique, ordered S01..S13
- every narration line covered exactly once; no gaps/overlaps in frames; covers 0..total_frames
- start/end frames within [0, total_frames]
- evidence ids valid and not rejected
- required scientific visual constraints present per line (L05/L07/L08/L09/L10/L11/L12/L13)
- required on-screen conditions present (200 mA/cm², 转引, 对数坐标, 面积电阻, 作者解释, 示意图)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SB = ROOT / "data" / "storyboard.json"
TL = ROOT / "data" / "timeline.json"
EV = ROOT / "data" / "evidence.json"
SCRIPT = ROOT / "data" / "script.json"


def main() -> int:
    errors: list[str] = []
    sb = json.loads(SB.read_text(encoding="utf-8"))
    tl = json.loads(TL.read_text(encoding="utf-8"))
    ev = {e["evidence_id"]: e for e in json.loads(EV.read_text(encoding="utf-8"))}
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    shots = sb["shots"]

    if sb.get("script_version") != script.get("script_version"):
        errors.append("storyboard script_version != script.json")
    if sb.get("fps") != tl.get("fps") or sb.get("total_frames") != tl.get("total_frames"):
        errors.append("storyboard fps/total_frames mismatch timeline")

    ids = [s["shot_id"] for s in shots]
    if len(ids) != len(set(ids)):
        errors.append("duplicate shot_id")
    if ids != [f"S{i:02d}" for i in range(1, len(ids) + 1)]:
        errors.append(f"shot ids not sequential: {ids}")

    prev_end = 0
    covered_lines: list[str] = []
    for s in shots:
        if s["start_frame"] >= s["end_frame"]:
            errors.append(f"{s['shot_id']}: non-positive frame span")
        if s["start_frame"] != prev_end:
            errors.append(f"{s['shot_id']}: start_frame {s['start_frame']} != previous end {prev_end}")
        if s["end_frame"] > tl["total_frames"]:
            errors.append(f"{s['shot_id']}: end_frame beyond total_frames")
        prev_end = s["end_frame"]
        for f in ("visual_goal", "objects", "motion", "on_screen_text", "evidence_ids", "visual_constraints", "transition", "camera"):
            if not s.get(f):
                errors.append(f"{s['shot_id']}: missing {f}")
        for lid in s["line_ids"]:
            covered_lines.append(lid)
            if lid not in [l["line_id"] for l in script["lines"]]:
                errors.append(f"{s['shot_id']}: unknown line id {lid}")
        for eid in s["evidence_ids"]:
            if eid not in ev:
                errors.append(f"{s['shot_id']}: unknown evidence {eid}")
            elif ev[eid].get("verification_status") != "verified":
                errors.append(f"{s['shot_id']}: evidence {eid} not verified")
        for e in s["evidence_ids"]:
            pass
    if prev_end != tl["total_frames"]:
        errors.append(f"last shot ends at {prev_end} != total_frames {tl['total_frames']}")
    if covered_lines != [l["line_id"] for l in script["lines"]]:
        errors.append(f"line coverage {covered_lines} != script order")

    # M9: shot boundary rule — shot i starts when line i's speech starts (first shot from frame 0)
    # and lasts until line i+1's speech starts (last shot to total_frames). Pauses keep the previous scene.
    if not sb.get("shot_boundary_rule"):
        errors.append("missing shot_boundary_rule")
    pb = sb.get("pause_behavior") or {}
    if pb.get("subtitle") != "hidden outside [line.start_frame, line.end_frame)":
        errors.append("pause_behavior.subtitle policy missing/incorrect")
    if not pb.get("scene"):
        errors.append("pause_behavior.scene missing")
    tl_lines = tl["lines"]
    for i, s in enumerate(shots):
        want_start = 0 if i == 0 else tl_lines[i]["start_frame"]
        want_end = tl_lines[i + 1]["start_frame"] if i < len(shots) - 1 else tl["total_frames"]
        if s["start_frame"] != want_start:
            errors.append(f"{s['shot_id']}: start_frame {s['start_frame']} != line start {want_start}")
        if s["end_frame"] != want_end:
            errors.append(f"{s['shot_id']}: end_frame {s['end_frame']} != next line start / total {want_end}")
        if s.get("speech_start_frame") != tl_lines[i]["start_frame"] or s.get("speech_end_frame") != tl_lines[i]["end_frame"]:
            errors.append(f"{s['shot_id']}: speech frame bounds do not match timeline")
        if s.get("gap_tail_sec") != tl_lines[i].get("gap_after_sec"):
            errors.append(f"{s['shot_id']}: gap_tail_sec {s.get('gap_tail_sec')} != timeline gap_after_sec {tl_lines[i].get('gap_after_sec')}")
        # the line's speech must lie fully inside the shot (never cut off before speech ends)
        if not (s["start_frame"] <= tl_lines[i]["start_frame"] and tl_lines[i]["end_frame"] <= s["end_frame"]):
            errors.append(f"{s['shot_id']}: speech interval not contained in shot")

    alltext = {s["shot_id"]: " ".join(s["on_screen_text"]) + " " + " ".join(s["visual_constraints"]) + " " + s["visual_goal"] for s in shots}
    def need(shot, needle):
        if needle not in alltext[shot]:
            errors.append(f"{shot}: required content missing: {needle!r}")

    need("S01", "示意图，非严格比例")
    need("S02", "V(V)"); need("S02", "V(IV)"); need("S02", "V(III)"); need("S02", "V(II)")
    need("S03", "VO₂⁺"); need("S03", "VO²⁺"); need("S03", "V³⁺"); need("S03", "V²⁺")
    need("S04", "抑制钒离子交叉"); need("S04", "质子")
    need("S05", "往往"); need("S05", "反比例")
    need("S06", "刚性含萘聚苯并咪唑"); need("S06", "NPBI")
    need("S07", "WAXS"); need("S07", "3.6 Å"); need("S07", "示意图，非严格比例")
    need("S08", "3.6 Å"); need("S08", "8.1 Å"); need("S08", "4.12 Å"); need("S08", "1.4 µm"); need("S08", "转引")
    need("S08", "不按比例"); need("S08", "不画完整水合质子挤过 3.6 Å 孔")
    need("S09", "作者解释"); need("S09", "亲水性"); need("S09", "超薄膜厚度")
    need("S10", "对数坐标"); need("S10", "2.28×10⁻⁷"); need("S10", "6.01×10⁻⁵"); need("S10", "1/264"); need("S10", "渗透池")
    need("S11", "面积电阻"); need("S11", "非质子电导率"); need("S11", "0.015"); need("S11", "0.08"); need("S11", "1/5")
    need("S12", "单电池"); need("S12", "200 mA/cm²"); need("S12", "98.57"); need("S12", "81.72"); need("S12", "500")
    need("S13", "单电池"); need("S13", "电堆"); need("S13", "长期运行"); need("S13", "作者解释")

    # color semantics constant
    cs = sb.get("colors", {})
    want = {"V2": "#6B4C9A", "V3": "#2E7D5B", "V4": "#2B6CB0", "V5": "#D9A21B"}
    for k, v in want.items():
        if cs.get(k, "").upper() != v:
            errors.append(f"color {k} expected {v}, got {cs.get(k)}")

    print("PASS" if not errors else "FAIL")
    print(f"shots={len(shots)} lines={len(covered_lines)} frames_span=0..{prev_end}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
