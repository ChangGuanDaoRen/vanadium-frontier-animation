#!/usr/bin/env python3
"""build_handout.py (M11) — structured evidence validation + one-page classroom handout generator.

Outputs:
  - docs/15-classroom-one-page-handout.md
  - dist/handout/classroom-handout.html   (print-ready A4; then: node tools/print_handout.mjs -> PDF)

M11: numbers are validated STRUCTURALLY against the specific evidence records (E-008..E-012),
their source_id / value / unit / conditions / components, and against the derived_values in script.json.
A plain substring search over the whole evidence.json is no longer used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "data" / "evidence.json"
SCRIPT = ROOT / "data" / "script.json"
SOURCES = ROOT / "data" / "sources.json"
MD = ROOT / "docs" / "15-classroom-one-page-handout.md"
HTML = ROOT / "dist" / "handout" / "classroom-handout.html"


def _find(ev_list, eid):
    return next((e for e in ev_list if e.get("evidence_id") == eid), None)


def _comp(e, cid):
    return next((c for c in (e.get("components") or []) if c.get("component_id") == cid), None)


def validate_evidence(ev_list: list[dict], script: dict, sources: list[dict]) -> list[str]:
    """Return a list of structural problems (empty = OK). Pure function for tests."""
    errors: list[str] = []
    src = {s["source_id"]: s for s in sources}
    ev = {e["evidence_id"]: e for e in ev_list if isinstance(e, dict)}

    if "S-001" not in src or src["S-001"].get("full_text_verified") is not True:
        errors.append("S-001 missing or not full_text_verified")
    if src.get("S-004", {}).get("full_text_verified") is not False:
        errors.append("S-004 must be present with full_text_verified=false (not used as a source)")

    def need(eid, cond, msg):
        if eid not in ev:
            errors.append(f"missing evidence {eid}")
            return None
        if not cond(ev[eid]):
            errors.append(f"{eid}: {msg}")
        return ev[eid]

    e008 = need("E-008", lambda e: e.get("source_id") == "S-001" and e.get("value") == "3.6" and e.get("unit") == "Å"
                and "WAXS" in e.get("claim", "") and "3.6" in e.get("claim", "")
                and "致密" in e.get("claim", ""), "must be S-001, 3.6 Å, WAXS-derived dense pore (claim)")
    if e008:
        if "WAXS" not in e008.get("conditions", "") or "3.6" not in e008.get("conditions", ""):
            errors.append("E-008: conditions must mention WAXS and 3.6 Å")
        a, b = _comp(e008, "E-008a"), _comp(e008, "E-008b")
        if not a or a.get("basis") != "direct_measurement":
            errors.append("E-008: E-008a must be direct_measurement")
        if not b or b.get("basis") != "cited_literature_value" or "转引" not in b.get("statement", ""):
            errors.append("E-008: E-008b must be cited_literature_value (转引)")

    e009 = need("E-009", lambda e: e.get("source_id") == "S-001" and str(e.get("value")) == "2.28e-7"
                and e.get("unit") == "cm²/h" and "6.01" in e.get("claim", "") and "VO²⁺" in e.get("claim", "")
                and "纳菲昂" not in e.get("claim", "") and "Nafion 212" in e.get("claim", ""),
                "must be S-001 VO²⁺ permeability 2.28e-7 cm²/h vs Nafion 212 6.01e-5")
    if e009:
        cond = e009.get("conditions", "")
        for needle in ("渗透池", "1.4", "VO²⁺", "Nafion 212"):
            if needle not in cond:
                errors.append(f"E-009: conditions must keep {needle!r}")

    e010 = need("E-010", lambda e: e.get("source_id") == "S-001" and str(e.get("value")) == "4.12"
                and e.get("unit") == "Å" and "4.12" in e.get("claim", "") and "转引" in e.get("claim", ""),
                "must be S-001 hydrated proton 4.12 Å cited value")
    if e010:
        a, b, c = _comp(e010, "E-010a"), _comp(e010, "E-010b"), _comp(e010, "E-010c")
        if not a or a.get("basis") != "cited_literature_value":
            errors.append("E-010: E-010a (4.12 Å) must be cited_literature_value (转引)")
        if not b or b.get("basis") != "author_interpretation":
            errors.append("E-010: E-010b (ultralow thickness) must be author_interpretation")
        if not c or c.get("basis") != "author_interpretation":
            errors.append("E-010: E-010c (hydrophilicity) must be author_interpretation")
        if "作者解释" not in e010.get("conditions", ""):
            errors.append("E-010: conditions must state author interpretation boundary")

    e011 = need("E-011", lambda e: e.get("source_id") == "S-001" and str(e.get("value")) == "0.015"
                and e.get("unit") == "Ω·cm²" and "面积电阻" in e.get("claim", "")
                and "0.08" in e.get("claim", "") and "Nafion 212" in e.get("claim", ""),
                "must be S-001 area resistance (AR) 0.015 Ω·cm² vs Nafion 212 0.08 Ω·cm²")
    if e011:
        if "电导率" in e011.get("claim", ""):
            errors.append("E-011: claim must not describe area resistance as conductivity (电导率)")

    e012 = need("E-012", lambda e: e.get("source_id") == "S-001" and "98.57" in str(e.get("value", ""))
                and "81.72" in str(e.get("value", "")) and "500" in str(e.get("value", ""))
                and "单电池" in e.get("conditions", "") and "200 mA/cm²" in e.get("conditions", ""),
                "must be S-001 single-cell CE 98.57 / EE 81.72 / 500 cycles at 200 mA/cm²")

    # derived values must be computed from the actual evidence numbers and consistent with script.json
    lines = {l["line_id"]: l for l in script.get("lines", [])}
    l10, l11 = lines.get("L10"), lines.get("L11")
    if not l10 or not l11:
        errors.append("script.json missing L10/L11 derived values")
    else:
        dv10 = (l10.get("derived_values") or [None])[0]
        if not dv10:
            errors.append("L10 missing derived_values")
        else:
            try:
                if abs(float(dv10["numerator"]) - 6.01e-5) > 1e-12 or abs(float(dv10["denominator"]) - 2.28e-7) > 1e-14:
                    errors.append("L10 derived numerator/denominator are not the E-009 values (6.01e-5 / 2.28e-7)")
                if abs(dv10["numerator"] / dv10["denominator"] - dv10["computed_value"]) > 0.01:
                    errors.append("L10 derived computed_value does not equal numerator/denominator")
                if abs(dv10["computed_value"] - 263.596) > 0.05:
                    errors.append("L10 derived value should be ≈263.6")
                if "264" not in dv10.get("rounded_display", ""):
                    errors.append("L10 rounded_display must state ~264 (1/264)")
                if "二百六十四分之一" not in l10.get("tts_text", ""):
                    errors.append("L10 tts_text must state 二百六十四分之一")
                if dv10.get("source_evidence_ids") != ["E-009"]:
                    errors.append("L10 derived value must cite E-009 only")
            except (KeyError, TypeError, ValueError, ZeroDivisionError):
                errors.append("L10 derived_values malformed")
        dv11 = (l11.get("derived_values") or [None])[0]
        if not dv11:
            errors.append("L11 missing derived_values")
        else:
            try:
                if abs(float(dv11["numerator"]) - 0.08) > 1e-12 or abs(float(dv11["denominator"]) - 0.015) > 1e-12:
                    errors.append("L11 derived numerator/denominator are not the E-011 values (0.08 / 0.015)")
                if abs(dv11["numerator"] / dv11["denominator"] - dv11["computed_value"]) > 0.01:
                    errors.append("L11 derived computed_value does not equal numerator/denominator")
                if abs(dv11["computed_value"] - 5.3333) > 0.02:
                    errors.append("L11 derived value should be ≈5.33")
                if "1/5" not in dv11.get("rounded_display", "") and "五分之一" not in l11.get("tts_text", ""):
                    errors.append("L11 rounded_display/tts should state ~1/5 (五分之一)")
                if dv11.get("source_evidence_ids") != ["E-011"]:
                    errors.append("L11 derived value must cite E-011 only")
            except (KeyError, TypeError, ValueError, ZeroDivisionError):
                errors.append("L11 derived_values malformed")

    # lecture-facing wording checks in script
    if "一百" not in "".join(l.get("tts_text", "") for l in script.get("lines", [])):
        pass
    l08 = lines.get("L08", {})
    if "转引" not in l08.get("tts_text", ""):
        errors.append("L08 tts_text must state 转引 (cited values)")
    l09 = lines.get("L09", {})
    if "作者认为" not in l09.get("tts_text", "") or "亲水性" not in l09.get("tts_text", ""):
        errors.append("L09 tts_text must attribute explanation to authors and mention hydrophilicity")
    l12 = lines.get("L12", {})
    for needle in ("单电池", "二百毫安每平方厘米", "八十一", "七二", "五百"):
        if needle not in l12.get("tts_text", ""):
            errors.append(f"L12 tts_text missing {needle!r}")
    if "电堆" not in "".join(l.get("tts_text", "") for l in script.get("lines", []) if l.get("line_id") == "L13"):
        errors.append("L13 must mention 电堆 boundary")
    return errors


REQUIRED_TEXT = ["2.28×10⁻⁷", "6.01×10⁻⁵", "0.015", "0.08", "3.6 Å", "1.4 µm", ">8.1 Å", "4.12 Å",
                 "98.57", "81.72", "500", "200 mA/cm²", "1/264", "1/5", "转引", "作者解释", "面积电阻",
                 "不是质子电导率", "单电池", "WAXS"]
FORBIDDEN_TEXT = ["质子电导率 0.015", "0.015 Ω·cm² 是质子电导率", "已实现商业化", "电堆已获验证",
                  "简单筛分机制已被证实", "长期商业运行已验证"]


def check_handout_text(text: str) -> list[str]:
    errs = [f"handout missing {n!r}" for n in REQUIRED_TEXT if n not in text]
    errs += [f"handout contains forbidden phrase {n!r}" for n in FORBIDDEN_TEXT if n in text]
    return errs


def main() -> int:
    ev = json.loads(EV.read_text(encoding="utf-8"))
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    errs = validate_evidence(ev, script, sources)
    if errs:
        print("FAIL: structured evidence validation failed:")
        for e in errs:
            print("ERROR", e)
        return 1

    md = """# 课堂一页讲义 · 全钒液流电池的膜

> 配套动画《钒前沿动画 · 全钒液流电池的膜》（86.5 s）使用。全部数字来自已核验文献（见文末参考文献与 `docs/14-reference-and-evidence-sheet.md`）。

## 1. 全钒液流电池怎么工作

- **正极液**：VO₂⁺（V(V)，五价，黄）/ VO²⁺（V(IV)，四价，蓝）
- **负极液**：V³⁺（V(III)，三价，绿）/ V²⁺（V(II)，二价，紫）
- **同一种钒**靠氧化态变化储存和释放电能；能量主要储存在**钒电解液**里（不是储存在电极材料里）。

## 2. 膜的三项作用与两难

1. 分隔正负极电解液；
2. **抑制钒离子交叉**（交叉会造成自放电与容量衰减）；
3. 让**质子**通过，维持电荷平衡。

膜要抑制钒离子交叉，又要保持质子传导——这两种性能**往往难以兼得**（是普遍趋势，不是严格反比例定律）。

## 3. NPBI@HEP 的关键结果（2025，一手研究）

| 指标 | NPBI@HEP | Nafion 212（对照） |
|---|---:|---:|
| VO²⁺ 渗透率（常规渗透池） | 2.28×10⁻⁷ cm²/h | 6.01×10⁻⁵ cm²/h |
| 面积电阻（AR） | 0.015 Ω·cm² | 0.08 Ω·cm² |

- 膜厚 **1.4 µm**；致密结构孔尺寸约 **3.6 Å**（WAXS 推算）；水合钒离子 **>8.1 Å**、水合质子 **4.12 Å**（均为论文转引值）。
- 单电池、**200 mA/cm²**：库仑效率 CE **98.57%**、能量效率 EE **81.72%**、稳定循环 **500 圈**。
- 派生比较：渗透率约 **1/264**（6.01×10⁻⁵ ÷ 2.28×10⁻⁷）；面积电阻约为对照的 **1/5**（0.08 ÷ 0.015 ≈ 5.3）。

## 4. 这些结果还不能证明什么

- 1/264 与 1/5 是**派生比值**，不是论文直接给出的数字。
- **面积电阻不是质子电导率**（0.015 Ω·cm² 与 0.08 Ω·cm² 都是面积电阻）。
- 3.6 Å 比转引的水合质子（4.12 Å）还小，因此**不能**把该结构理解成“只挡钒、放质子”的简单孔径筛分。
- 超薄膜厚与较高亲水性“有助于减轻小孔对质子传输的不利影响”是**作者解释**（可能机制），不是被直接观测证实的完整微观路径。
- **单电池成绩 ≠ 工业电堆成绩**：500 圈是论文报告的实验室单电池循环数，不等于长期商业运行验证；电堆放大与长期运行仍待检验。

## 5. 参考文献

- [S-001] Yan, J.; Yuan, X.; Liang, Z.; Lu, W.; Li, X. A Stable Ultrathin Porous Membrane based on Rigid Polymer by Phase Separation for Flow Batteries. *Transactions of Tianjin University* **2025**, 31(3), 320–329. DOI: 10.1007/s12209-025-00435-3
- [S-002] Ye, J.; Xia, L.; Li, H.; De Arquer, F. P. G.; Wang, H. The Critical Analysis of Membranes toward Sustainable and Efficient Vanadium Redox Flow Batteries. *Advanced Materials* **2024**, 36(28), 2402090. DOI: 10.1002/adma.202402090
- [S-003] Huynh, T. T. K.; Yang, T.; P S, N.; Yang, Y.; Ye, J.; Wang, H. Construction of High-Performance Membranes for Vanadium Redox Flow Batteries: Challenges, Development, and Perspectives. *Nano-Micro Letters* **2025**, 17, 260. DOI: 10.1007/s40820-025-01736-x

> 证据 ID 与页码/图表对照见 `docs/14-reference-and-evidence-sheet.md`；所有结构图均为示意图（非严格比例）。
"""
    errs = check_handout_text(md)
    if errs:
        print("FAIL: handout markdown checks:")
        for e in errs:
            print("ERROR", e)
        return 1
    MD.write_text(md, encoding="utf-8")

    html = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>课堂一页讲义 · 全钒液流电池的膜</title>
<style>
  @page { size: A4 portrait; margin: 11mm 12mm; }
  :root { --paper:#F3EFE4; --ink:#1E1C18; --soft:#4A463C; --rule:#C9BFAC;
          --V2:#6B4C9A; --V3:#2E7D5B; --V4:#2B6CB0; --V5:#D9A21B; --cross:#B23A2E; --proton:#1A6B7A; }
  * { box-sizing: border-box; }
  html, body { margin:0; padding:0; background:#fff; color:var(--ink);
    font-family:"Microsoft YaHei","SimHei",sans-serif; font-size:10.2pt; line-height:1.5; }
  .page { width:186mm; min-height:273mm; margin:0 auto; background:var(--paper); padding:7mm 7.5mm 6mm; position:relative; }
  header { display:flex; align-items:baseline; justify-content:space-between; border-bottom:2.2px solid var(--ink); padding-bottom:2mm; margin-bottom:3mm; }
  h1 { font-size:21pt; margin:0; letter-spacing:.5px; }
  header .sub { font-size:8pt; color:var(--soft); text-align:right; line-height:1.35; }
  .grid { display:grid; grid-template-columns: 1fr 1fr; gap:4mm 5mm; }
  section { break-inside: avoid; }
  section.full { grid-column: 1 / -1; }
  h2 { font-size:11.4pt; margin:0 0 1.4mm; padding-left:2.2mm; border-left:4px solid var(--ink); }
  p { margin:0 0 1.2mm; }
  ul, ol { margin:0; padding-left:4.6mm; }
  li { margin:0.3mm 0; }
  .chip { display:inline-block; padding:0 1.6mm; border-radius:9px; font-weight:700; font-size:8.4pt; line-height:1.55; }
  .v5 { background:var(--V5); color:var(--ink); } .v4 { background:var(--V4); color:#fff; }
  .v3 { background:var(--V3); color:#fff; } .v2 { background:var(--V2); color:#fff; }
  .ln { display:flex; gap:1.6mm; align-items:baseline; margin:0.6mm 0; }
  .ln b.k { min-width:13mm; }
  table { width:100%; border-collapse:collapse; font-size:9.8pt; margin:1mm 0 1.4mm; }
  th, td { border:1px solid var(--rule); padding:1.1mm 1.6mm; text-align:right; }
  th:first-child, td:first-child { text-align:left; }
  thead th { background:#E9E1CF; }
  .warn { background:#FBF3DD; border:1px solid #C9A227; border-radius:2mm; padding:1.6mm 2.2mm 1.2mm; }
  .warn li { margin:0.45mm 0; }
  .refs { font-size:8.2pt; color:var(--ink); line-height:1.38; }
  .refs li { margin:0.2mm 0; }
  footer { position:absolute; left:7.5mm; right:7.5mm; bottom:3.4mm; display:flex; justify-content:space-between;
    font-size:7pt; color:var(--soft); border-top:1px solid var(--rule); padding-top:1.2mm; }
  .kv { color:var(--soft); }
  .num { font-variant-numeric: tabular-nums; }
</style>
</head>
<body>
<div class="page">
  <header>
    <h1>全钒液流电池的膜</h1>
    <div class="sub">课堂一页讲义 · 配套动画《钒前沿动画》86.5 s<br>全部数字来自已核验文献（见文末）</div>
  </header>

  <div class="grid">
    <section>
      <h2>1. 全钒液流电池怎么工作</h2>
      <div class="ln"><b class="k">正极液</b><span><span class="chip v5">VO₂⁺ · V(V) · 五价</span> ↔ <span class="chip v4">VO²⁺ · V(IV) · 四价</span></span></div>
      <div class="ln"><b class="k">负极液</b><span><span class="chip v3">V³⁺ · V(III) · 三价</span> ↔ <span class="chip v2">V²⁺ · V(II) · 二价</span></span></div>
      <p style="margin-top:1.2mm">同一种钒，靠<b>氧化态变化</b>储存和释放电能；能量主要储存在<b>钒电解液</b>里（不是电极材料）。</p>
    </section>

    <section>
      <h2>2. 膜的三项作用与两难</h2>
      <ol>
        <li>分隔正负极电解液；</li>
        <li><b>抑制钒离子交叉</b>（交叉会自放电、容量衰减）；</li>
        <li>让<b>质子</b>通过，维持电荷平衡。</li>
      </ol>
      <p style="margin-top:1.2mm">抑制钒离子交叉与保持质子传导<b>往往难以兼得</b>——这是普遍趋势，不是严格反比例定律。</p>
    </section>

    <section class="full">
      <h2>3. NPBI@HEP 的关键结果（2025，一手研究：刚性含萘聚苯并咪唑超薄多孔膜）</h2>
      <table>
        <thead><tr><th>指标（对照 Nafion 212）</th><th>NPBI@HEP</th><th>Nafion 212</th><th>说明</th></tr></thead>
        <tbody>
          <tr><td>VO²⁺ 渗透率（常规渗透池）</td><td class="num">2.28×10⁻⁷ cm²/h</td><td class="num">6.01×10⁻⁵ cm²/h</td><td>NPBI 约为对照的 <b>1/264</b>（派生值）</td></tr>
          <tr><td>面积电阻（AR）</td><td class="num">0.015 Ω·cm²</td><td class="num">0.08 Ω·cm²</td><td>NPBI 约为对照的 <b>1/5</b>（派生比较）</td></tr>
        </tbody>
      </table>
      <div class="grid" style="gap:1mm 5mm">
        <p><b>膜厚</b> 1.4 µm；致密结构孔尺寸约 <b>3.6 Å</b>（WAXS 推算）。水合钒离子 &gt;8.1 Å、水合质子 4.12 Å（均为论文<b>转引值</b>）。</p>
        <p><b>单电池 · 200 mA/cm²</b>：库仑效率 CE <b>98.57%</b>、能量效率 EE <b>81.72%</b>、稳定循环 <b>500 圈</b>。</p>
      </div>
    </section>

    <section class="full warn">
      <h2>4. 这些结果还不能证明什么</h2>
      <ul>
        <li><b>1/264、1/5 是派生比值</b>（由 6.01×10⁻⁵ ÷ 2.28×10⁻⁷ ≈ 264；0.08 ÷ 0.015 ≈ 5.3 计算），不是论文直接给出的数字。</li>
        <li><b>面积电阻不是质子电导率</b>：0.015 Ω·cm² 与 0.08 Ω·cm² 都是面积电阻（AR）。</li>
        <li>3.6 Å 比转引的水合质子（4.12 Å）还小，<b>不能</b>把它理解成“只挡钒、放质子”的简单孔径筛分。</li>
        <li>“超薄膜厚度 + 较高亲水性有助于减轻小孔对质子传输的不利影响”是<b>作者解释</b>（可能机制），不是被直接观测证实的完整微观路径。</li>
        <li><b>单电池成绩 ≠ 工业电堆成绩</b>：500 圈是论文报告的实验室单电池循环数，不等于长期商业运行验证；电堆放大与长期运行仍待检验。</li>
      </ul>
    </section>

    <section class="full">
      <h2>5. 参考文献</h2>
      <ol class="refs">
        <li>[S-001] Yan, J.; Yuan, X.; Liang, Z.; Lu, W.; Li, X. A Stable Ultrathin Porous Membrane based on Rigid Polymer by Phase Separation for Flow Batteries. <i>Transactions of Tianjin University</i> <b>2025</b>, 31(3), 320–329. DOI: 10.1007/s12209-025-00435-3</li>
        <li>[S-002] Ye, J.; Xia, L.; Li, H.; De Arquer, F. P. G.; Wang, H. The Critical Analysis of Membranes toward Sustainable and Efficient Vanadium Redox Flow Batteries. <i>Advanced Materials</i> <b>2024</b>, 36(28), 2402090. DOI: 10.1002/adma.202402090</li>
        <li>[S-003] Huynh, T. T. K.; Yang, T.; P S, N.; Yang, Y.; Ye, J.; Wang, H. Construction of High-Performance Membranes for Vanadium Redox Flow Batteries: Challenges, Development, and Perspectives. <i>Nano-Micro Letters</i> <b>2025</b>, 17, 260. DOI: 10.1007/s40820-025-01736-x</li>
      </ol>
    </section>
  </div>

  <footer>
    <span>颜色仅表示钒氧化态：V²⁺ 紫 / V³⁺ 绿 / VO²⁺ 蓝 / VO₂⁺ 黄。所有结构图为示意图（非严格比例）。</span>
    <span>证据 ID 与页码见 docs/14-reference-and-evidence-sheet.md</span>
  </footer>
</div>
</body>
</html>
"""
    import re, html as _html
    html_text = _html.unescape(re.sub(r"<[^>]+>", " ", html))
    errs = check_handout_text(html_text)
    if errs:
        print("FAIL: handout html checks:")
        for e in errs:
            print("ERROR", e)
        return 1
    HTML.parent.mkdir(parents=True, exist_ok=True)
    HTML.write_text(html, encoding="utf-8")
    print(f"OK handout: {MD.relative_to(ROOT)}, {HTML.relative_to(ROOT)} (structured evidence checks passed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
