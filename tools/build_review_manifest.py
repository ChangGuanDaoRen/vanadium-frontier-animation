#!/usr/bin/env python3
"""build_review_manifest.py — build data/audio-review-manifest.json for the local listening workbench.

The manifest is the single source of truth for:
  - the 13 narration lines (text, WAV path/url, duration, sha256, focus notes),
  - the spoken-term -> line occurrence mapping (every expected phrase is asserted to exist in tts_text),
  - display-only terms (never spoken; must NOT be reviewed in audio).

Usage: python tools/build_review_manifest.py
"""
from __future__ import annotations

import hashlib
import json
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "data" / "script.json"
TIMELINE = ROOT / "data" / "timeline.json"
PACING = ROOT / "data" / "pacing.json"
PRON = ROOT / "data" / "pronunciation.json"
OUT = ROOT / "data" / "audio-review-manifest.json"
LINES_DIR = ROOT / "dist" / "audio" / "lines"

# Per-line listening focus (same wording as docs/12-audio-listening-guide.md)
FOCUS = {
    "L01": ["全钒液流电池", "电解液"],
    "L02": ["氧化态变化", "储存和释放电能"],
    "L03": ["五价", "四价", "三价", "二价（价序是否清楚、不跳字）"],
    "L04": ["抑制钒离子交叉", "质子通过", "维持电荷平衡"],
    "L05": ["抑制钒离子交叉", "保持质子传导", "往往难以兼得"],
    "L06": ["2025 年（读“二零二五年”）", "刚性含萘聚苯并咪唑（全称逐字）", "超薄多孔膜"],
    "L07": ["致密结构", "宽角 X 射线散射（不读字母 W-A-X-S）", "三点六埃（不读字母 Å）"],
    "L08": ["转引的", "水合离子", "三点六埃", "一点四微米（不读“mu m”）"],
    "L09": ["作者认为", "超薄膜厚度", "较高亲水性"],
    "L10": ["四价钒酰离子（“酰”读 xiān，不读 xī）", "纳菲昂二一二（不是“二百一十二”）", "二百六十四分之一"],
    "L11": ["面积电阻", "零点零一五欧姆平方厘米（不读 Ω / cm²）", "纳菲昂二一二", "五分之一"],
    "L12": ["单电池", "二百毫安每平方厘米", "能量效率", "百分之八十一点七二", "五百圈"],
    "L13": ["作者解释", "待验证", "电堆", "长期运行待检验"],
}

# term_id -> [(line_id, expected spoken phrase that must appear literally in tts_text, note)]
OCCURRENCES = {
    "T-001": [("L03", "五价", "“五价和四价钒”中的“五价”（VO₂⁺ 公式本身不朗读）")],
    "T-002": [("L03", "四价", "“五价和四价钒”中的“四价”"),
              ("L10", "四价钒酰", "“四价钒酰离子渗透率”：“酰”读 xiān，不读 xī")],
    "T-003": [("L03", "三价", "“负极液是三价和二价钒”中的“三价”")],
    "T-004": [("L03", "二价", "“三价和二价钒”中的“二价”")],
    "T-005": [("L06", "刚性含萘聚苯并咪唑", "全称逐字（刚性-含萘-聚苯并咪唑），不简读为 PBI")],
    "T-006": [("L10", "纳菲昂二一二", "不是“二百一十二”，不读英文 Nafion"),
              ("L11", "纳菲昂二一二", "与 L10 读法必须一致")],
    "T-007": [("L07", "三点六埃", "“埃”不读字母 Å"),
              ("L08", "三点六埃", "与 L07 一致")],
    "T-008": [("L08", "一点四微米", "“微米”不读 mu m")],
    "T-009": [("L07", "宽角 X 射线散射", "全称，不逐个读字母 W-A-X-S")],
    "T-010": [("L11", "欧姆平方厘米", "不读 omega / cm²")],
    "T-011": [("L12", "毫安每平方厘米", "不读字母缩写 mA/cm²")],
    "T-014": [("L12", "能量效率", "“能量效率百分之八十一点七二”")],
    "T-016": [("L10", "二百六十四分之一", "“二百六十四分之一”，不是“二百六十四倍”")],
    "T-017": [("L11", "五分之一", "“五分之一”，不是“五倍”")],
}


def main() -> int:
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    pacing = json.loads(PACING.read_text(encoding="utf-8"))
    pron = json.loads(PRON.read_text(encoding="utf-8"))

    lines_by_id = {l["line_id"]: l for l in script["lines"]}
    tl_by_id = {e["line_id"]: e for e in tl["lines"]}
    pron_by_id = {t["term_id"]: t for t in pron}

    spoken_terms = [t for t in pron if t.get("spoken_in_audio")]
    display_terms = [t for t in pron if t.get("spoken_in_audio") is False]

    # validate mapping: every spoken term has >=1 occurrence; every occurrence phrase exists in tts_text
    term_occurrences = {}
    for t in spoken_terms:
        tid = t["term_id"]
        occ = OCCURRENCES.get(tid, [])
        if not occ:
            raise SystemExit(f"spoken term {tid} ({t['display_form']}) has no occurrence mapping")
        items = []
        for lid, phrase, note in occ:
            tts = lines_by_id[lid]["tts_text"]
            if phrase not in tts:
                raise SystemExit(f"{tid} phrase {phrase!r} not found in {lid} tts_text: {tts!r}")
            items.append({"line_id": lid, "phrase": phrase, "note": note})
        term_occurrences[tid] = items
    for tid in OCCURRENCES:
        if tid not in pron_by_id:
            raise SystemExit(f"occurrence mapping references unknown term {tid}")
        if not pron_by_id[tid].get("spoken_in_audio"):
            raise SystemExit(f"occurrence mapping references non-spoken term {tid}")

    lines_out = []
    for l in script["lines"]:
        lid = l["line_id"]
        e = tl_by_id[lid]
        wav = LINES_DIR / f"{lid}_48k.wav"
        if not wav.exists():
            raise SystemExit(f"missing line wav {wav}")
        with wave.open(str(wav), "rb") as w:
            dur = w.getnframes() / w.getframerate()
        sha = hashlib.sha256(wav.read_bytes()).hexdigest()
        line_terms = []
        for tid, occ in term_occurrences.items():
            for o in occ:
                if o["line_id"] == lid:
                    line_terms.append({
                        "term_id": tid,
                        "display_form": pron_by_id[tid]["display_form"],
                        "tts_form": pron_by_id[tid]["tts_form"],
                        "phrase": o["phrase"],
                        "expected": o["note"],
                    })
        lines_out.append({
            "line_id": lid,
            "tts_text": l["tts_text"],
            "subtitle_text": l["subtitle_text"],
            "audio_file": f"dist/audio/lines/{lid}_48k.wav",
            "audio_url": f"/audio/{lid}_48k.wav",
            "sha256": sha,
            "duration_sec": round(dur, 4),
            "start_sec": e["start_sec"],
            "end_sec": e["end_sec"],
            "gap_after_sec": e["gap_after_sec"],
            "focus": FOCUS[lid],
            "term_occurrences": line_terms,
        })

    terms_out = []
    for t in pron:
        if t.get("spoken_in_audio"):
            terms_out.append({
                "term_id": t["term_id"],
                "display_form": t["display_form"],
                "tts_form": t["tts_form"],
                "pronunciation": t["pronunciation"],
                "spoken_rendering": t["spoken_rendering"],
                "notes": t["notes"],
                "occurrences": [
                    {"line_id": o["line_id"], "phrase": o["phrase"], "expected": o["note"]}
                    for o in term_occurrences[t["term_id"]]
                ],
            })
    display_out = [
        {"term_id": t["term_id"], "display_form": t["display_form"], "tts_form": t["tts_form"],
         "notes": t["notes"], "state": "not_spoken / not_applicable_display_only"}
        for t in display_terms
    ]

    manifest = {
        "schema_version": "1.0",
        "script_version": script["script_version"],
        "pacing_version": pacing["pacing_version"],
        "generated_by": "tools/build_review_manifest.py",
        "audio_dir": "dist/audio/lines",
        "verdict_values": ["pass", "issue", "uncertain", "pending"],
        "line_count": len(lines_out),
        "spoken_term_count": len(terms_out),
        "display_only_term_count": len(display_out),
        "lines": lines_out,
        "terms": terms_out,
        "display_only_terms": display_out,
    }
    OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK manifest: lines={len(lines_out)} spoken_terms={len(terms_out)} display_only={len(display_out)} "
          f"occurrences={sum(len(t['occurrences']) for t in terms_out)} -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
