#!/usr/bin/env python3
"""build_references.py (M11) — generate the reference & evidence sheet from data (no hardcoded citations).

Outputs:
  - docs/14-reference-and-evidence-sheet.md   (repo document; may mention S-004 in a clearly-separated internal note)
  - tools/release_REFERENCES.txt              (release package; S-004 is never mentioned)

Citations (authors / title / journal / year / DOI) are built from data/sources.json; page/figure locations,
evidence nature and components come from data/evidence.json; line usage comes from data/script.json.
M11: L13's mixed nature is split explicitly (single-cell scope vs author interpretation vs boundary judgement).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources.json"
EVIDENCE = ROOT / "data" / "evidence.json"
SCRIPT = ROOT / "data" / "script.json"
MD_OUT = ROOT / "docs" / "14-reference-and-evidence-sheet.md"
TXT_OUT = ROOT / "tools" / "release_REFERENCES.txt"

BASIS_LABEL = {
    "direct_measurement": "一手实测（本文测量）",
    "paper_statement": "论文陈述（材料/定义）",
    "review_synthesis": "综述归纳",
    "mixed": "混合（见分量）",
    "cited_literature_value": "论文转引文献值（非本文实测）",
    "author_interpretation": "作者解释（非直接观测）",
    "review_statement": "综述陈述（已按证据规则处置）",
}

# L13 mixes three different natures; spell them out instead of a blanket label
L13_NATURE = {
    "E-012": "单电池实验范围（该句“这只是单电池结果”限定 E-012 的单电池条件，不是新的测量）",
    "E-010": "作者解释部分（“作者解释待验证”指 E-010b/c 的作者解释，非直接观测）",
}
L13_BOUNDARY_NOTE = ("L13 的“电堆和长期运行也待检验”是基于论文实验范围（单电池、500 圈）作出的边界判断，"
                     "既不是论文对电堆的实测，也不是论文对长期商业运行的验证结论。")

BOUNDARIES = [
    "NPBI 全称是 rigid naphthalene-containing polybenzimidazole（刚性含萘聚苯并咪唑），不是泛指的普通 PBI。",
    "3.6 Å 是 WAXS（宽角 X 射线散射，散射矢量 Q ≈ 1.74 Å⁻¹）对致密结构孔尺寸的推算值，不是孔壁厚度，也不是直接电镜成像。",
    "1.4 µm 是 NPBI@HEP 膜厚。",
    "水合钒离子 >8.1 Å 属于论文转引数据（引文 [26,33]），不是本文直接测量。",
    "水合质子 4.12 Å 属于论文转引数据，不是本文直接测量。",
    "3.6 Å 甚至小于转引的水合质子尺寸（4.12 Å），因此不能把该结构解释成“只挡钒、放质子”的简单孔径筛分机制。",
    "超薄膜厚度与较高亲水性有助于减轻小孔对质子传输的不利影响——这是作者提出的解释，不是直接观测到的完整微观传输路径。",
    "VO²⁺ 渗透率（2.28×10⁻⁷ cm²/h）不是电导率。",
    "0.015 Ω·cm² 与 0.08 Ω·cm² 是面积电阻（AR），不是质子电导率。",
    "CE 98.57%、EE 81.72%、500 圈来自单电池、200 mA/cm² 条件下的测试结果（论文报告）。",
    "不得把单电池结果外推为工业电堆、商业化性能或长期运行已经得到验证。",
]


def _initials(full: str) -> str:
    """'Yan, Jingkun' -> 'Yan, J.'; 'De Arquer, F. Pelayo Garcia' -> 'De Arquer, F. P. G.'"""
    if "," not in full:
        return full
    last, rest = [p.strip() for p in full.split(",", 1)]
    parts = [p for p in rest.replace("-", " ").split() if p]
    ini = " ".join(p[0] + "." for p in parts)
    return f"{last}, {ini}" if ini else last


def cite(src: dict) -> str:
    authors = "; ".join(_initials(a) for a in src.get("authors", []))
    return f"{authors} {src['title']}. {src['journal']}, {src['publication_year']}. DOI: {src['doi']}"


def validate_sources_for_references(sources: list[dict], evidence: list[dict], script: dict) -> list[str]:
    """Structural checks used by tests: only verified, used sources are cited; DOIs come from data."""
    errors: list[str] = []
    by_id = {s["source_id"]: s for s in sources}
    used = sorted({e["source_id"] for e in evidence
                   if e.get("verification_status") == "verified" and e.get("source_id") in by_id})
    cited = [sid for sid in used if by_id[sid].get("full_text_verified") is True]
    if cited != ["S-001", "S-002", "S-003"]:
        errors.append(f"unexpected cited sources: {cited}")
    if by_id.get("S-004", {}).get("full_text_verified") is not False:
        errors.append("S-004 must stay full_text_verified=false and never be cited")
    if "S-004" in cited:
        errors.append("S-004 must not be cited as a reference")
    for sid in cited:
        s = by_id[sid]
        for field in ("title", "authors", "publication_year", "doi", "journal"):
            if not s.get(field):
                errors.append(f"{sid} missing {field} in sources.json")
    return errors


def main() -> int:
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    errs = validate_sources_for_references(sources, evidence, script)
    if errs:
        print("FAIL: references validation:")
        for e in errs:
            print("ERROR", e)
        return 1
    src_by_id = {s["source_id"]: s for s in sources}
    ev_by_id = {e["evidence_id"]: e for e in evidence}
    ev_lines: dict[str, list[str]] = {}
    for line in script["lines"]:
        for eid in line.get("evidence_ids", []):
            ev_lines.setdefault(eid, []).append(line["line_id"])
    cited_ids = ["S-001", "S-002", "S-003"]

    md: list[str] = []
    A = md.append
    A("# 科学引用与证据来源表（M11）")
    A("")
    A("- 日期：2026-12-24")
    A("- 适用：课堂动画《钒前沿动画 · 全钒液流电池的膜》（脚本 v004）与一页式讲义")
    A("- 生成方式：`python tools/build_references.py`（文献信息由 `data/sources.json` 动态生成；页码/图表取自 `data/evidence.json`；句号映射取自 `data/script.json`）")
    A("- 本表只列已核验且用于本动画的来源（S-001、S-002、S-003）；未通过全文核验的文献不作为依据。")
    A("")
    A("## 1. 正式参考文献")
    A("")
    for sid in cited_ids:
        s = src_by_id[sid]
        kind = "一手研究论文（本片核心锚点）" if sid == "S-001" else "综述"
        A(f"**[{sid}]** {cite(s)}")
        A("")
        A(f"- 类型：{kind}；期刊信息：{s['journal']}；全文核验：{'是' if s['full_text_verified'] else '否'}")
        A("")
    A("## 2. 成片口播内容与出处（逐句）")
    A("")
    A("| 句号 | 成片内容摘要（tts_text） | 证据 ID | 来源 | 证据台账定位（PDF 页 / 印刷页 / 图表） | 性质 |")
    A("|---|---|---|---|---|---|")
    for line in script["lines"]:
        for eid in line["evidence_ids"]:
            e = ev_by_id[eid]
            sid = e["source_id"]
            loc = f"PDF p{e.get('pdf_page')} / 印刷 p{e.get('printed_page')} / {e.get('figure_or_table')}"
            if line["line_id"] == "L13":
                basis = L13_NATURE.get(eid, BASIS_LABEL.get(e.get("evidence_basis"), e.get("evidence_basis")))
            else:
                basis = BASIS_LABEL.get(e.get("evidence_basis"), e.get("evidence_basis"))
            A(f"| {line['line_id']} | {line['tts_text']} | {eid} | {sid} | {loc} | {basis} |")
    A("")
    A(f"> {L13_BOUNDARY_NOTE}")
    A("")
    A("## 3. 证据台账全表（可用条目）")
    A("")
    A("| 证据 ID | 主题 | 数值 / 要点 | 来源 | 定位 | 性质 | 用于句号 |")
    A("|---|---|---|---|---|---|---|")
    for e in evidence:
        if e.get("verification_status") != "verified":
            continue
        sid = e["source_id"]
        val = e.get("value")
        unit = e.get("unit") or ""
        valtxt = ("—" if val is None else (str(val) + (" " + unit if unit else "")).strip()).replace("|", "/")
        basis = BASIS_LABEL.get(e.get("evidence_basis"), e.get("evidence_basis"))
        comps = e.get("components") or []
        if comps:
            comp_txt = "；".join(f"{c['component_id']}={BASIS_LABEL.get(c.get('basis'), c.get('basis'))}" for c in comps)
            basis = f"{basis}（{comp_txt}）" if e.get("evidence_basis") == "mixed" else basis
        loc = f"PDF p{e.get('pdf_page')} / 印刷 p{e.get('printed_page')} / {e.get('figure_or_table')}"
        used = ", ".join(ev_lines.get(e["evidence_id"], [])) or "（未进入最终口播）"
        A(f"| {e['evidence_id']} | {e.get('topic','').replace('|','/')} | {valtxt[:90]} | {sid} | {loc} | {basis} | {used} |")
    A("")
    A("### 3.1 派生值（由原文数值计算，不是论文直接给出的数字）")
    A("")
    l10 = next(l for l in script["lines"] if l["line_id"] == "L10")["derived_values"][0]
    l11 = next(l for l in script["lines"] if l["line_id"] == "L11")["derived_values"][0]
    A("| 派生量 | 公式 | 数值 | 来源 |")
    A("|---|---|---:|---|")
    A(f"| Nafion 212 / NPBI@HEP 的 VO²⁺ 渗透率比 | {l10['formula']} | {l10['computed_value']:.1f} ≈ 264（约 1/264） | 由 E-009 两个原文数值计算；论文未直接给出该倍数 |")
    A(f"| Nafion 212 / NPBI@HEP 的面积电阻比 | {l11['formula']} | {l11['computed_value']:.2f} ≈ 5（NPBI 约为对照 1/5） | 由 E-011 两个原文数值计算；论文表述 approximately five times lower |")
    A("")
    A("### 3.2 已否决/未使用的证据（不进入成片与讲义）")
    A("")
    A("| 证据 ID | 内容 | 处置 |")
    A("|---|---|---|")
    for e in evidence:
        if e.get("verification_status") == "verified":
            continue
        A(f"| {e['evidence_id']} | {e.get('topic','').replace('|','/')} | `{e.get('verification_status')}`：{e.get('rejected_reason') or e.get('notes','')} |")
    A("")
    A("说明：S-004（`Balanced-state electrolytes overcome crossover in vanadium redox flow batteries`）在 Zotero 中仅有元数据、缺主文全文（`full_text_verified=false`），**不是**本动画的证据来源，不在正式参考文献之列，也不用于课堂讲义。两篇综述（S-002、S-003）共享通讯作者，不构成相互独立验证；方向 A 的一手数据锚点是 S-001。")
    A("")
    A("## 4. 科学边界（引用与使用这些数字时必须同时说明）")
    A("")
    for i, b in enumerate(BOUNDARIES, 1):
        A(f"{i}. {b}")
    A("")
    A("## 5. 引用格式提示（课堂/作业里引用时）")
    A("")
    A("- 引用具体数字（如 2.28×10⁻⁷ cm²/h、0.015 Ω·cm²、CE 98.57%、EE 81.72%）时请引 S-001，并保留条件（VO²⁺、常规渗透池、NPBI@HEP 1.4 µm；200 mA/cm² 单电池）。")
    A("- 引用“选择性与质子传导往往存在权衡”“膜的三项作用”等背景时引 S-002 / S-003，并注明是综述。")
    A("- 约 1/264 与约 1/5 是派生比值，引用时应写“根据 S-001 数据计算”，不要写成论文直接结论。")
    A("- 转引值（>8.1 Å、4.12 Å）应标注“转引自 S-001 所引文献”或直接引 S-001 并说明是转引。")

    MD_OUT.write_text("\n".join(md) + "\n", encoding="utf-8")

    # ---- plain text for the release package (never mentions S-004) ----
    t: list[str] = []
    T = t.append
    T("钒前沿动画 · 全钒液流电池的膜 —— 科学引用与证据来源")
    T("Vanadium Frontier Animation — References and Evidence Sources")
    T("=" * 72)
    T("")
    T("本片与配套讲义的数字与结论均来自下列已核验文献（证据台账 data/evidence.json）。")
    T("页码与图表来自论文 PDF 核对记录；PDF 不随包分发，请通过 DOI 获取原文。")
    T("")
    T("一、参考文献（References）")
    T("-" * 72)
    for sid in cited_ids:
        s = src_by_id[sid]
        T(f"[{sid}] {cite(s)}")
        T(f"      类型：{'一手研究论文（本片核心锚点）' if sid == 'S-001' else '综述'}；全文核验：是")
        T("")
    T("二、关键内容与出处（Key claims -> evidence -> page/figure）")
    T("-" * 72)
    for line in script["lines"]:
        for eid in line["evidence_ids"]:
            e = ev_by_id[eid]
            loc = f"PDF p{e.get('pdf_page')}, printed p{e.get('printed_page')}, {e.get('figure_or_table')}"
            if line["line_id"] == "L13":
                basis = L13_NATURE.get(eid, BASIS_LABEL.get(e.get("evidence_basis"), e.get("evidence_basis")))
            else:
                basis = BASIS_LABEL.get(e.get("evidence_basis"), e.get("evidence_basis"))
            T(f"{line['line_id']}  [{eid}]  {e['source_id']}  {loc}")
            T(f"       性质：{basis}")
            T(f"       内容：{line['tts_text']}")
            T(f"       证据：{e.get('topic','')} — {str(e.get('claim',''))[:160]}")
            T("")
    T("说明：" + L13_BOUNDARY_NOTE)
    T("")
    T("三、派生值（Calculated, not directly reported）")
    T("-" * 72)
    T(f"* 约 1/264 = {l10['formula']} = {l10['computed_value']:.1f}  （由 S-001 的 E-009 两个数值计算）")
    T(f"* 约 1/5   = {l11['formula']} = {l11['computed_value']:.2f}  （由 S-001 的 E-011 两个数值计算；论文表述 approximately five times lower）")
    T("")
    T("四、科学边界（Boundaries — must be stated when citing）")
    T("-" * 72)
    for i, b in enumerate(BOUNDARIES, 1):
        T(f"{i:2d}. {b}")
    T("")
    T("五、说明")
    T("-" * 72)
    T("* 两篇综述（S-002、S-003）共享通讯作者，不构成相互独立验证；一手数据锚点是 S-001。")
    T("* 未通过全文核验的文献不作为本片依据，也不在参考文献列表中。")
    T("* 本片所有结构图为示意图（非严格比例），未复制论文原图。")
    T("")
    TXT_OUT.write_text("\n".join(t), encoding="utf-8")
    print(f"OK references: {MD_OUT.relative_to(ROOT)} ({len(md)} lines), {TXT_OUT.relative_to(ROOT)} ({len(t)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
