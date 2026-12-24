# M2 旁白审阅报告（M2.1 v002 历史 + M2.2 v003 当前）

- 日期：2026-12-23
- 阶段：本文分两部分——第 1–11 节为 **M2.1（v002）** 记录（历史）；第 12 节起为 **M2.2（v003）** 记录（当前）。
- 当前版本：`v004`（`approved_via_user_delegation`，见 §19 与 `docs/09-production-decisions.md`）
- 状态：方向 A、约 90 秒、浅色视觉方向经**用户委托按推荐方案**采用（2026-12-24，`decision_source=user_delegated_recommendation`）；TTS 参数已由用户于 2026-12-23 直接决定（见 `docs/07-m3-tts-test.md`）。**M2.2 阶段未调用 Fish Audio、未生成任何音频/字幕/分镜/HTML/MP4。**

---

## 第 1 部分：M2.1（v002）历史记录

> 以下第 1–11 节写于 M2.1 阶段。文中“本阶段未调用 Fish Audio”“实际时长待 M3”等均为**当时状态**；M3 已于 2026-12-23 完成（见 `docs/07-m3-tts-test.md`）。

### 1. 审阅结论（v002）

v001 的自动检查通过，但存在若干不能靠自动检查发现或放过的表达问题：L01 的证据口径、L04/L05 的过度简化与绝对化、L08 数学比较符号歧义、L09 机制层级、L10 数量级不准确、L11/L12 对照条件和显示字段不完整、L13 边界表达。v002 已逐项修正。

### 2. L01–L13 逐句修订（v001 → v002）

| 句号 | 处理 | 说明 |
|---|---|---|
| L01 | 修改 | 由“把电存进两个钒溶液罐”改为“把能量储存在钒电解液里”；E-001 PDF p1 原文明说 `energy is stored in the electrolyte`。`两个电解液罐` 只在 E-001 PDF p2 Fig. 1b 的系统示意中出现，保留为视觉背景，不再作为旁白断言。 |
| L02 | 微调 | 改为“靠氧化态变化储存和释放电能”，更准确表达氧化还原储能。 |
| L03 | 微调 | 加“钒”字，明确五价/四价/三价/二价都是钒物种；与 `VO₂⁺`=五价、`VO²⁺`=四价、`V³⁺`=三价、`V²⁺`=二价一致。 |
| L04 | 修改 | 由“两罐之间隔着膜：挡住钒离子、让质子通过”改为“正负极电解液隔着膜：既要抑制钒离子交叉，又要让质子通过，维持电荷平衡”；保留 E-003 的膜功能三项，不暗示膜阻断所有物质。 |
| L05 | 修改 | 删除“挡钒越强/导电越好”的严格反比句式，改为“这两种性能往往难以兼得”；“往往”对应 E-006 的 `somewhat correlated` / `often`，不把趋势写成必然物理定律。 |
| L06 | 微调 | 首次出现显示中文全称“刚性含萘聚苯并咪唑（NPBI）”；TTS 读全称；不泛化为普通 PBI。 |
| L07 | 微调 | 保留“蛋形大孔 + 致密结构 / WAXS 3.6 Å”；新增“示意图，非严格比例”限制。 |
| L08 | 修改 | 屏幕文字由 `3.6 Å < 水合钒离子 >8.1 Å` 改为独立标注：`致密孔 ≈3.6 Å；水合钒离子 >8.1 Å（转引）；水合质子 4.12 Å（转引）；膜厚 1.4 µm`；不再使用 `<` 造成对象歧义。TTS 改为“比水合钒离子小，也小于水合质子；而膜只有 1.4 微米厚”。 |
| L09 | 修改 | 由“超薄厚度缩短质子路径，弥补小孔阻力”改为“作者认为，薄膜厚和亲水性，有助于减轻小孔对质子传输的不利影响”；把 E-010b（厚度）与 E-010c（亲水性/吸水率）都标为作者解释，不包装成直接观测。 |
| L10 | 修改 | 删除“十的负七次方量级 / 低约两个数量级”；改为“四价钒酰离子的渗透率，约为纳菲昂二一二的二百六十四分之一”。display 同时列出 2.28×10⁻⁷ 与 6.01×10⁻⁵ cm²/h、VO²⁺、渗透池条件与“派生值”标记。 |
| L11 | 保留+补充 | 旁白保留“面积电阻 0.015 Ω·cm²，约为 Nafion 212 的五分之一”；display 补全对照 `Nafion 212：0.08 Ω·cm²` 与 `1/5`，并注明“面积电阻（AR），非质子电导率”。 |
| L12 | 保留+补充 | 旁白保留“单电池、200 mA/cm²、EE 81.72%、500 圈”；display 补全 CE 98.57%、EE 81.72%、500 圈与“单电池”条件；CE 只显示不口播。 |
| L13 | 修改 | 由“这只是单电池结果；机制解释、电堆和长期寿命仍待验证”改为“这只是单电池结果；作者解释还需验证，电堆和长期运行也待检验”；既肯定已展示的单电池结果，又限定工程放大与机制验证距离。 |

### 3. 科学数据与派生值核对（v002）

| 句号 | 数字 | 原始来源 / 定位 | 是否派生 | 条件 |
|---|---|---|---|---|
| L10 | 2.28×10⁻⁷ cm²/h；6.01×10⁻⁵ cm²/h | E-009，DTLRX6L2，PDF p5（印刷 p324），Fig. 4a | 原文数值；1/264 为派生 | 常规渗透池；NPBI@HEP 1.4 µm 与 Nafion 212 对照；测试对象 VO²⁺ |
| L10 | 1/264（约 264 倍） | 6.01×10⁻⁵ ÷ 2.28×10⁻⁷ = 263.596 ≈ 264（约 2.42 个数量级） | **派生值** | 由 E-009 两个原文数值计算，不是论文直接给出的倍数 |
| L11 | 0.015 Ω·cm²；0.08 Ω·cm² | E-011，DTLRX6L2，PDF p5/p6/p7（印刷 p324/325/326），Fig. 5 / Conclusion | 原文数值；约 1/5 为派生比较 | 面积电阻（AR）测量；主文未详列温度/电解液，详见 SI Table S1（未读 SI） |
| L11 | 约 1/5 | 0.08 ÷ 0.015 = 5.333 → 约 5.3 倍；论文表述 approximately five times lower | **派生比较** | 旁白用“约五分之一”，display 标 1/5 |
| L12 | CE 98.57%；EE 81.72%；500 圈 | E-012，DTLRX6L2，PDF p1（摘要）与 PDF p7（Fig. 7a,b） | 原文数值 | 单电池；200 mA/cm²；不是电堆/商业化性能 |

### 4. 时长预算（v002）

- 句数：13；汉字数：333；预计语音时长：90.00 s；预计总时长：94.60 s（含句间 0.25 s × 12、片头 0.8 s、片尾 0.8 s）
- 时长预算 85–95 s：PASS（文字估算，不是 TTS 实测）

段落时长比例：开场 9.18 s（10.2%）｜背景 5.95 s（6.6%）｜问题 15.68 s（17.4%）｜方案 12.17 s（13.5%）｜机制 15.68 s（17.4%）｜结果 24.06 s（26.7%）｜边界 7.30 s（8.1%）。

### 5. 自动校验实际输出（M2.1 阶段，v002，exit 0）

```text
PASS
script_version=v002
lines=13
total_chars=333
section_seconds=hook=9.18s(10.2%) context=5.95s(6.6%) problem=15.68s(17.4%) solution=12.17s(13.5%) mechanism=15.68s(17.4%) result=24.06s(26.7%) boundary=7.30s(8.1%)
factual_lines=13
factual_lines_with_evidence=13
evidence_coverage=100%
unique_evidence_ids=10
formula_errors=0
unit_errors=0
derived_value_errors=0
specific_rule_errors=0
invalid_evidence_refs=0
rejected_evidence_refs=0
pending_evidence_refs=0
evidence_not_in_content_brief=0
subtitle_errors=0
estimated_speech_duration=90.00s
estimated_total_duration=94.60s
duration_budget=PASS
```

### 6. 证据类型分布与引用（v002）

v002 的 10 个 unique Evidence：`review_synthesis` 4（E-001、E-002、E-003、E-006）；`paper_statement` 1（E-007）；`mixed` 2（E-008、E-010）；`direct_measurement` 3（E-009、E-011、E-012）。按来源类型：primary 6 条；review 4 条。两篇综述（S-002、S-003）共享通讯作者，仍不能作为相互独立的验证；方向 A 的一手锚点是 E-007–E-012（S-001，DTLRX6L2）。

### 7. L07–L09 视觉风险（v002 阶段记录）

- L07：膜截面示意只展示蛋形大孔与致密结构，WAXS 曲线与 3.6 Å 为标注；必须写“示意图，非严格比例”。
- L08：把孔尺寸、膜厚、水合离子尺寸分成独立标注；水合钒离子 >8.1 Å 与水合质子 4.12 Å 标注“转引”。钒离子交叉受抑制用功能性箭头；质子传输只用示意流线。禁止画一个完整水合质子球体挤过 3.6 Å 孔。
- L09：只表现作者提出的解释；画面必须标“作者解释”，与实测数据用不同颜色或线型区分。
- 所有结构示意图均非严格比例；不得制造原论文未证明的微观传输过程。

### 8. 术语发音与 TTS 状态（v002 阶段记录）

- `data/pronunciation.json` 共 17 个术语，全部标 `tts_verification_status: pending_audio_test`。
- **M2.1 阶段当时未调用 Fish Audio**；这些只是设计读法，不是实测发音。

### 9. 仍不能确定的研究数据 / 限制（v002 阶段记录）

1. E-013 的 [43] Yang et al. 2014、[44] Liu et al. 2017 不在 Zotero 库，0.6/0.3 nm 仅为综述报告值，未独立核验，且不用于 NPBI 特定机制。
2. E-008b 的水合钒 >8.1 Å、E-010a 的水合质子 4.12 Å 是 DTLRX6L2 转引值，原始文献未在 Zotero 库独立核验。
3. E-010b/E-010c 的超薄厚度与亲水性作用是作者解释，不是直接观测。
4. 面积电阻与拉伸强度的详细测试条件主文未列全，指向 SI Table S1 等；尚未读取 SI。
5. S-004（KS3Y256J）无主文 PDF，仅登记为文献缺口。

### 10. 需要用户确认（v002 阶段记录）

D1 主题、D2 90 秒、D3 视觉方向、D4 认可 v002 全文、D5 TTS 授权——当时均为待确认。

### 11. M2.1 修改的文件（v002 阶段记录）

- `data/script.json`：v001 → v002
- `data/pronunciation.json`：术语表修订，全部加 `tts_verification_status: pending_audio_test`
- `docs/05-narration-script.md`、`docs/06-m2-review.md`、`tools/check_script.py`
- `data/evidence.json`、`docs/01-content-brief.md`、`docs/02-evidence-ledger.md`、`docs/00-research-review.md`、`docs/04-m1-acceptance.md`：同步 E-010c 与 E-009 派生比值说明

---

## 第 2 部分：M2.2（v003）收尾修订

> 本节起为当前阶段记录。M2.2 只改旁白与文档、校验器；未调用 Fish Audio、未生成正式音频。

### 12. v002 → v003 逐句修改

| 句号 | 改了什么 | v002 | v003 | 理由 |
|---|---|---|---|---|
| L01 | 压缩 | 全钒液流电池，把能量储存在钒电解液里。 | 全钒液流电池，能量储存在钒电解液里。 | 去掉口语虚词“把”，语义不变；为 L08/L09 的字数腾出空间 |
| L02 | 不变 | 同一种钒，靠氧化态变化储存和释放电能。 | 同句 | — |
| L03 | 压缩 | 正极液里是五价和四价钒，负极液里是三价和二价钒。 | 正极液是五价和四价钒，负极液是三价和二价钒。 | 删两个“里”，价态映射不变 |
| L04 | 压缩 | 正负极电解液隔着膜：既要抑制钒离子交叉，又要让质子通过，维持电荷平衡。 | 正负极液隔着膜：既要抑制钒离子交叉，又要让质子通过，维持电荷平衡。 | “正负极液”承接 L03 的“正极液/负极液”，三项功能与术语不动 |
| **L05** | **修订（重点）** | 但膜要挡住钒离子，又要保持质子传导，这两种性能往往难以兼得。 | 但膜要抑制钒离子交叉，又要保持质子传导，往往难以兼得。 | ① 删“挡住钒离子”（绝对阻断式表达），改为“抑制钒离子交叉”，与 L04 逐字一致；② 保留“往往”；③ 删“这两种性能”（可由 L04 与 display 承接）。display/subtitle/visual_intent/purpose 同步改为“抑制钒离子交叉 vs 保持质子传导” |
| L06 | 不变 | 2025 年，研究者用刚性含萘聚苯并咪唑，做出超薄多孔膜。 | 同句 | 全称保留，不泛化为 PBI |
| L07 | 压缩 | 大孔之间是致密结构，宽角 X 射线散射估算孔径约三点六埃。 | 大孔间是致密结构，宽角 X 射线散射估算孔径约三点六埃。 | “大孔间”省一字；WAXS 读法、3.6 Å 与“估算”不动 |
| **L08** | **修订（重点）** | 三点六埃的孔，比水合钒离子小，也小于水合质子；而膜只有一点四微米厚。 | 论文称，致密孔小于两种水合离子，尺寸为转引值；膜厚仅一点四微米。 | ① 口播明示水合离子尺寸是转引值（原句未说明来源）；② “致密孔”对应 WAXS 推算的致密区孔尺寸，不写成“孔只挡钒、放质子”；③ 不再逐一罗列两个离子尺寸（display 保留独立标注）；display 增加“（WAXS 推算）”并把“转引”标在两个尺寸后；visual_intent/visual_constraints 增加“不得画成简单筛分机制”“水合离子尺寸必须标注转引” |
| **L09** | **修订（重点）** | 作者认为，薄膜厚和亲水性，有助于减轻小孔对质子传输的不利影响。 | 作者认为，超薄膜厚度和较高亲水性，有助于减轻小孔对质子传输的不利影响。 | 按审阅意见补“超薄”“较高”；保留“作者认为”“有助于”的作者解释归属；display/subtitle 同步为“超薄膜厚度 + 较高亲水性” |
| L10 | 压缩 | 四价钒酰离子的渗透率，约为纳菲昂二一二的二百六十四分之一。 | 四价钒酰离子渗透率，约为纳菲昂二一二的二百六十四分之一。 | 删一个“的”；VO²⁺=四价钒酰离子、1/264 派生值不动 |
| L11 | 不变 | 面积电阻零点零一五欧姆平方厘米，约为纳菲昂二一二的五分之一。 | 同句 | 单位口播、约 1/5 均保留 |
| L12 | 不变 | 单电池在二百毫安每平方厘米下，能量效率百分之八十一点七二，稳定循环五百圈。 | 同句 | 单电池、200 mA/cm²、EE 81.72%、500 圈全部保留 |
| L13 | 压缩 | 这只是单电池结果；作者解释还需验证，电堆和长期运行也待检验。 | 这只是单电池结果；作者解释待验证，电堆和长期运行待检验。 | “还需验证”→“待验证”、删“也”，不改变边界含义 |

**与建议稿的两处措辞取舍（需说明）：**

1. L05 建议稿用“限制钒离子交叉”，本稿用“抑制钒离子交叉”：同一段要求写明“与 L04 的‘抑制钒离子交叉’保持术语一致”，L04 的 TTS 与校验器均使用“抑制”，故取逐字一致。若用户更想要“限制”，只改 L05 一处即可。
2. L08 建议稿“按论文转引数据，这种致密孔小于两种水合离子”可能被听成 3.6 Å 也是转引值；本稿改为“论文称，致密孔小于两种水合离子，尺寸为转引值”，把“转引”限定在水合离子尺寸上（3.6 Å 是本文 WAXS 推算）。

### 13. 全片科学表达终审（L01–L13，v003）

| 句号 | 核对点 | 结论 | 依据 |
|---|---|---|---|
| L01 | 能量储存在钒电解液 | 通过 | E-001 PDF p1 `energy is stored in the electrolyte` |
| L02 | 同一种钒靠氧化态变化充放电 | 通过 | E-002 钒电对 |
| L03 | V(V)/V(IV) 正极、V(III)/V(II) 负极；VO₂⁺=五价、VO²⁺=四价、V³⁺=三价、V²⁺=二价 | 通过 | E-002；`data/pronunciation.json` T-001–T-004 |
| L04 | 膜三项功能，不写成阻断一切 | 通过 | E-003 `prevent … from cross-mixing` / `proton conduction to maintain charge balance` |
| L05 | 只写“往往难以兼得”，不写严格反比，不写“挡住” | 通过 | E-006 `somewhat correlated` / `often` / `invariably leads to` |
| L06 | NPBI 始终用全称“刚性含萘聚苯并咪唑”，不泛化普通 PBI | 通过 | E-007 |
| L07 | WAXS 读“宽角 X 射线散射”；3.6 Å 是致密区孔尺寸（Q≈1.74 Å⁻¹ 推算） | 通过 | E-008a PDF p5 Fig. 4b |
| L08 | 水合钒离子 >8.1 Å、水合质子 4.12 Å 为转引值；1.4 µm 为膜厚；不暗示原研究直接测得离子尺寸；不画简单筛分 | 通过 | E-008b、E-010a；旁白“尺寸为转引值”；display 两处“（转引）” |
| L09 | 超薄膜厚度 + 较高亲水性对质子传输的作用属作者解释 | 通过 | E-010b、E-010c（`author_interpretation`） |
| L10 | VO²⁺ 是四价钒酰离子；2.28×10⁻⁷ 与 6.01×10⁻⁵ cm²/h 派生约 264 倍（1/264） | 通过 | E-009 PDF p5 Fig. 4a；`derived_values` 263.596 |
| L11 | 0.015 与 0.08 Ω·cm² 指面积电阻（非电导率），约 1/5 | 通过 | E-011 PDF p5–p7；`derived_values` 5.333 |
| L12 | 单电池、200 mA/cm² 条件下 EE 81.72%、500 圈（CE 98.57% 仅显示） | 通过 | E-012 PDF p1 摘要、p7 Fig. 7 |
| L13 | 单电池结果不外推电堆/商业化；作者解释待验证 | 通过 | E-012、E-010 |

### 14. 字数与时长（v002 → v003）

文字估算口径未变：汉字只统计 `tts_text` 中的汉字；语速 3.7 字/秒；句间 0.25 s × 12；片头 0.8 s + 片尾 0.8 s。**全部由 `tools/check_script.py` 重算，无手工填写。** 文字估算不等于真实 TTS 时长；完整旁白实际时长将在 M4 正式配音阶段测量。

| 句号 | v002 字数 | v003 字数 | v002 估算 | v003 估算 | 变化 |
|---|---:|---:|---:|---:|---:|
| L01 | 17 | 16 | 4.59 s | 4.32 s | −0.27 |
| L02 | 17 | 17 | 4.59 s | 4.59 s | 0 |
| L03 | 22 | 20 | 5.95 s | 5.41 s | −0.54 |
| L04 | 31 | 29 | 8.38 s | 7.84 s | −0.54 |
| L05 | 27 | 24 | 7.30 s | 6.49 s | −0.81 |
| L06 | 21 | 21 | 5.68 s | 5.68 s | 0 |
| L07 | 24 | 23 | 6.49 s | 6.22 s | −0.27 |
| L08 | 30 | 28 | 8.11 s | 7.57 s | −0.54 |
| L09 | 28 | 32 | 7.57 s | 8.65 s | +1.08 |
| L10 | 27 | 26 | 7.30 s | 7.03 s | −0.27 |
| L11 | 28 | 28 | 7.57 s | 7.57 s | 0 |
| L12 | 34 | 34 | 9.19 s | 9.19 s | 0 |
| L13 | 27 | 25 | 7.30 s | 6.76 s | −0.54 |
| **合计** | **333** | **323** | **90.00 s** | **87.30 s** | **−2.70 s** |

| 项目 | v002 | v003 |
|---|---:|---:|
| 语音 | 90.00 s | 87.30 s |
| 句间停顿（0.25 s × 12） | 3.00 s | 3.00 s |
| 片头 + 片尾 | 1.60 s | 1.60 s |
| **总计** | **94.60 s** | **91.90 s** |

段落占比（v002 → v003）：开场 10.2% → 10.2%；背景 6.6% → 6.2%；问题 17.4% → 16.4%；方案 13.5% → 13.6%；机制 17.4% → 18.6%；结果 26.7% → 27.3%；边界 8.1% → 7.7%。

### 15. 自动校验实际输出（M2.2，v003）

#### 15.1 `python tools/check_evidence.py`（exit 0）

```text
PASS
sources=4
sources_full_text_verified=3
evidence_total=13
verified_total=12
pending_total=0
rejected_total=1
claim_referenced_verified=12
usable_for_content=12
unused_verified=0
rejected_excluded=1
missing_source=0
missing_page=0
missing_original_context=0
missing_unit=0
missing_conditions=0
invalid_schema=0
duplicate_source_ids=0
duplicate_evidence_ids=0
doi_errors=0
rejected_missing_reason=0
content_brief_refs=12
content_brief_claims=8
content_brief_ref_violations=0
chemistry_mapping_errors=0
```

#### 15.2 `python tools/check_script.py`（exit 0）

```text
PASS
script_version=v003
lines=13
total_chars=323
section_seconds=hook=8.91s(10.2%) context=5.41s(6.2%) problem=14.33s(16.4%) solution=11.90s(13.6%) mechanism=16.22s(18.6%) result=23.79s(27.3%) boundary=6.76s(7.7%)
factual_lines=13
factual_lines_with_evidence=13
evidence_coverage=100%
unique_evidence_ids=10
formula_errors=0
unit_errors=0
derived_value_errors=0
specific_rule_errors=0
invalid_evidence_refs=0
rejected_evidence_refs=0
pending_evidence_refs=0
evidence_not_in_content_brief=0
subtitle_errors=0
estimated_speech_duration=87.30s
estimated_total_duration=91.90s
duration_budget=PASS
duration_target_89_92=PASS
```

校验器本次加强（`tools/check_script.py`）：

- 期望版本改为 `v003`；
- L05：新增禁止“挡住/阻断”、必须含“抑制钒离子交叉”“保持质子传导”；
- L08：display 必须含 `WAXS`；tts 必须含“转引”“水合离子”“一点四微米”“致密孔”，禁止“挡住/筛”；
- L09：必须含“超薄”“膜厚”“有助于”；
- `pending_audio_test` 提示语改为“until M4 audio QC”；
- 新增 `duration_target_89_92` 统计项（89–92 s 为优化目标，不通过不判 FAIL，硬预算仍为 85–95 s）。

### 16. 仍不能确定的研究数据 / 限制（v003 延续）

1. E-008b 的水合钒 >8.1 Å、E-010a 的水合质子 4.12 Å 是 DTLRX6L2 转引值，原始文献 [26]/[33] 未在 Zotero 库独立核验。
2. E-010b/E-010c 的超薄厚度与亲水性作用是作者解释，不是直接观测。
3. 面积电阻的详细测试条件主文未列全，指向 SI Table S1；尚未读取 SI。
4. S-004（KS3Y256J）无主文 PDF，仅登记为文献缺口。
5. **v003 尚未获用户批准，尚未进入 M4 正式配音**；完整旁白的真实时长、采样率、逐术语发音与音色适配仍待 M4 实测。
6. M3 已实测：网页版返回 MP3 / 44.1 kHz / 单声道 / 128 kbps（见 `docs/07-m3-tts-test.md`）；母版需本地重采样至 48 kHz。

### 17. 需要用户确认（v003）

| 编号 | 事项 | 状态 |
|---|---|---|
| D1 | 是否采用方向 A（膜的导电性与选择性权衡） | 待确认 |
| D2 | 是否采用 90 秒目标时长 | 待确认 |
| D3 | 是否采用浅色教科书工程剖面视觉方向 | 待确认 |
| D4 | 是否认可 v003 旁白全文 | 待确认 |
| D5 | Fish Audio TTS 授权与预算 | 已由用户 2026-12-23 决定：网页版免费额度、熊大（`2640063170`）、S3 Pro、不充值、不用 API Key（`docs/07-m3-tts-test.md`） |

### 18. M2.2 修改的文件

- `data/script.json`：`v002` → `v003`（L01/L03/L04/L05/L07/L08/L09/L10/L13 的 tts_text；L05/L08/L09 的 display/subtitle/visual_intent/purpose/notes/constraints；全部行重算 `char_count`、`est_seconds`；顶层 `estimated_total_speech_sec`、`estimated_total_duration_sec`、`notes`）
- `docs/05-narration-script.md`：v003 文稿、段落表、术语状态说明、风险表、D 表
- `docs/06-m2-review.md`：本文（v002 历史 + v003 当前）
- `tools/check_script.py`：v003 版本、L05/L08/L09 规则、M4 提示语、89–92 统计
- `docs/07-m3-tts-test.md`：`v002` 引用改为 `v003（待批准）`，M4 指向 `docs/08-m4-audio-production-plan.md`
- `docs/03-classroom-standards.md`：语速验收说明改为“完整旁白实际时长将在 M4 正式配音阶段测量”
- `docs/01-content-brief.md`：D4 行更新为 M3 已决定（网页版免费额度、熊大、S3 Pro、不充值、不用 API Key）
- `docs/08-m4-audio-production-plan.md`：新增 M4 正式配音执行方案（本轮不执行）
- `data/pronunciation.json`：未改，17 个术语仍为 `pending_audio_test`


---

## 第 3 部分：v003 → v004（M2 最终制作稿）

- 日期：2026-12-24
- 决策：用户委托按推荐方案接受（`docs/09-production-decisions.md`）；`data/script.json` 的 `proposal_status` 由 `pending_user_approval` 改为 `approved_via_user_delegation`，并新增 `decision_source=user_delegated_recommendation`、`decision_date=2026-12-24`、`decision_record=docs/09-production-decisions.md`；每行 `status` 同步改为 `approved_via_user_delegation`。
- 唯一内容改动（L08 口播口语化）：

| 项 | v003 | v004 |
|---|---|---|
| L08 `tts_text` | 论文称，致密孔小于两种水合离子，尺寸为转引值；膜厚仅一点四微米。 | 转引的水合离子尺寸，都大于三点六埃的致密孔；膜厚仅一点四微米。 |

- 理由：v003 的“尺寸为转引值”紧跟在“两种水合离子”之后但可能被听成修饰“致密孔”（即误以为 3.6 Å 也是转引值）；v004 把“转引的”放在句首，只修饰水合离子尺寸，且复述“三点六埃”便于纯听觉理解。
- 字数与估算不变：L08 仍为 28 汉字 / 7.57 s；总字数 323、语音估算 87.30 s、总估算 91.90 s（`python tools/check_script.py` 重算通过）。
- `tools/check_script.py`：期望版本改为 `v004`；允许 `proposal_status` ∈ {`pending_user_approval`, `approved_via_user_delegation`, `frozen`}；`approved_via_user_delegation` 时必须给出 `decision_source=user_delegated_recommendation` 与 `decision_record`；行 `status` 必须与顶层状态一致（待审批时为 `draft`，否则同名）；L08 新增“转引的水合离子尺寸”“都大于”“三点六埃”断言。
- `display_text` / `subtitle_text` / `visual_intent` / `visual_constraints` 未变。
