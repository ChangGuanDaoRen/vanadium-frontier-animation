#!/usr/bin/env python3
"""build_references.py — generate the reference & evidence sheet (M10.2).

Outputs (deterministic, from data/sources.json + data/evidence.json + data/script.json):
  - docs/14-reference-and-evidence-sheet.md   (repo document)
  - tools/release_REFERENCES.txt              (plain-text version shipped in the release ZIP)

Only sources with full_text_verified=true that support the animation content are cited (S-001..S-003).
S-004 (no full text) is never listed as a reference; its gap status is documented internally only.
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

CITATION = {
    "S-001": "Yan, Jingkun; Yuan, Xianzhi; Liang, Zhenxing; Lu, Wenjing; Li, Xianfeng. A Stable Ultrathin Porous Membrane based on Rigid Polymer by Phase Separation for Flow Batteries. Transactions of Tianjin University, 2025, 31(3): 320–329. DOI: 10.1007/s12209-025-00435-3",
    "S-002": "Ye, Jiaye; Xia, Lu; Li, Huiyun; De Arquer, F. Pelayo Garcia; Wang, Hongxia. The Critical Analysis of Membranes toward Sustainable and Efficient Vanadium Redox Flow Batteries. Advanced Materials, 2024, 36(28): 2402090. DOI: 10.1002/adma.202402090",
    "S-003": "Huynh, Tan Trung Kien; Yang, Tong; P S, Nayanthara; Yang, Yang; Ye, Jiaye; Wang, Hongxia. Construction of High-Performance Membranes for Vanadium Redox Flow Batteries: Challenges, Development, and Perspectives. Nano-Micro Letters, 2025, 17: 260. DOI: 10.1007/s40820-025-01736-x",
}

BASIS_LABEL = {
    "direct_measurement": "一手实测（本文测量）",
    "paper_statement": "论文陈述（材料/定义）",
    "review_synthesis": "综述归纳",
    "mixed": "混合（见分量）",
    "cited_literature_value": "论文转引文献值（非本文实测）",
    "author_interpretation": "作者解释（非直接观测）",
    "review_statement": "综述陈述（已按证据规则处置）",
}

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


def citation_lines(src: dict) -> list[str]:
    sid = src["source_id"]
    return [
        f"[{sid}] {CITATION[sid]}",
    ]


def main() -> int:
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    src_by_id = {s["source_id"]: s for s in sources}
    ev_by_id = {e["evidence_id"]: e for e in evidence}
    ev_lines: dict[str, list[str]] = {}
    for line in script["lines"]:
        for eid in line.get("evidence_ids", []):
            ev_lines.setdefault(eid, []).append(line["line_id"])

    cited_ids = [s["source_id"] for s in sources if s.get("full_text_verified") is True]
    if cited_ids != ["S-001", "S-002", "S-003"]:
        raise SystemExit(f"unexpected cited source set: {cited_ids}")

    md: list[str] = []
    A = md.append
    A("# 科学引用与证据来源表（M10）")
    A("")
    A("- 日期：2026-12-24")
    A("- 适用：课堂动画《钒前沿动画 · 全钒液流电池的膜》（脚本 v004）与一页式讲义")
    A("- 生成方式：`python tools/build_references.py`（读取 `data/sources.json`、`data/evidence.json`、`data/script.json`；页码/图表取自证据台账，不靠记忆补写）")
    A("- 本表只列已核验且用于本动画的来源（S-001、S-002、S-003）；未通过全文核验的文献不作为依据。")
    A("")
    A("## 1. 正式参考文献")
    A("")
    for sid in cited_ids:
        s = src_by_id[sid]
        kind = "一手研究论文（本片核心锚点）" if sid == "S-001" else "综述"
        A(f"**[{sid}]** {CITATION[sid]}")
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
            basis = BASIS_LABEL.get(e.get("evidence_basis"), e.get("evidence_basis"))
            A(f"| {line['line_id']} | {line['tts_text']} | {eid} | {sid} | {loc} | {basis} |")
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
    A("| 派生量 | 公式 | 数值 | 来源 |")
    A("|---|---|---:|---|")
    A("| Nafion 212 / NPBI@HEP 的 VO²⁺ 渗透率比 | 6.01×10⁻⁵ ÷ 2.28×10⁻⁷ | 263.6 ≈ 264（约 1/264） | 由 E-009 两个原文数值计算；论文未直接给出该倍数 |")
    A("| Nafion 212 / NPBI@HEP 的面积电阻比 | 0.08 ÷ 0.015 | 5.33 ≈ 5（NPBI 约为对照 1/5） | 由 E-011 两个原文数值计算；论文表述 approximately five times lower |")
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

    # ---- plain text for the release package ----
    t: list[str] = []
    T = t.append
    T("钒前沿动画 · 全钒液流电池的膜 —— 科学引用与证据来源")
    T("Vanadium Frontier Animation — References and Evidence Sources")
    T("=" * 72)
    T("")
    T("本片与配套讲义的所有数字与结论均来自下列已核验文献（证据台账 data/evidence.json）。")
    T("页码与图表来自论文 PDF 核对记录；PDF 不随包分发，请通过 DOI 获取原文。")
    T("")
    T("一、参考文献（References）")
    T("-" * 72)
    for sid in cited_ids:
        s = src_by_id[sid]
        T(f"[{sid}] {CITATION[sid]}")
        T(f"      类型：{'一手研究论文（本片核心锚点）' if sid == 'S-001' else '综述'}；期刊：{s['journal']}")
        T("")
    T("二、关键内容与出处（Key claims -> evidence -> page/figure）")
    T("-" * 72)
    for line in script["lines"]:
        for eid in line["evidence_ids"]:
            e = ev_by_id[eid]
            loc = f"PDF p{e.get('pdf_page')}, printed p{e.get('printed_page')}, {e.get('figure_or_table')}"
            T(f"{line['line_id']}  [{eid}]  {e['source_id']}  {loc}")
            T(f"       内容：{line['tts_text']}")
            T(f"       证据：{e.get('topic','')} — {str(e.get('claim',''))[:160]}")
            T("")
    T("三、派生值（Calculated, not directly reported）")
    T("-" * 72)
    T("* 约 1/264 = 6.01e-5 / 2.28e-7 = 263.6  （由 S-001 的 E-009 两个数值计算）")
    T("* 约 1/5   = 0.08 / 0.015 = 5.33        （由 S-001 的 E-011 两个数值计算；论文表述 approximately five times lower）")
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
