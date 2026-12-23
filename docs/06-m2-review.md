# M2.1 旁白终审与科学表达修订报告（v002）

- 日期：2026-12-23
- 上一版：`v001`（`pending_user_approval`）
- 本版：`v002`（`pending_user_approval`）
- 状态：方向 A、90 秒、浅色视觉方向、TTS 授权均仍为**待用户确认**；本阶段未调用 Fish Audio，未生成音频/字幕/分镜/HTML/MP4。

## 1. 审阅结论

v001 的自动检查通过，但存在若干不能靠自动检查发现或放过的表达问题：L01 的证据口径、L04/L05 的过度简化与绝对化、L08 数学比较符号歧义、L09 机制层级、L10 数量级不准确、L11/L12 对照条件和显示字段不完整、L13 边界表达。v002 已逐项修正。

## 2. L01–L13 逐句修订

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

## 3. 科学数据与派生值核对

| 句号 | 数字 | 原始来源 / 定位 | 是否派生 | 条件 |
|---|---|---|---|---|
| L10 | 2.28×10⁻⁷ cm²/h；6.01×10⁻⁵ cm²/h | E-009，DTLRX6L2，PDF p5（印刷 p324），Fig. 4a | 原文数值；1/264 为派生 | 常规渗透池；NPBI@HEP 1.4 µm 与 Nafion 212 对照；测试对象 VO²⁺ |
| L10 | 1/264（约 264 倍） | 6.01×10⁻⁵ ÷ 2.28×10⁻⁷ = 263.596 ≈ 264（约 2.42 个数量级） | **派生值** | 由 E-009 两个原文数值计算，不是论文直接给出的倍数 |
| L11 | 0.015 Ω·cm²；0.08 Ω·cm² | E-011，DTLRX6L2，PDF p5/p6/p7（印刷 p324/325/326），Fig. 5 / Conclusion | 原文数值；约 1/5 为派生比较 | 面积电阻（AR）测量；主文未详列温度/电解液，详见 SI Table S1（未读 SI） |
| L11 | 约 1/5 | 0.08 ÷ 0.015 = 5.333 → 约 5.3 倍；论文表述 approximately five times lower | **派生比较** | 旁白用“约五分之一”，display 标 1/5 |
| L12 | CE 98.57%；EE 81.72%；500 圈 | E-012，DTLRX6L2，PDF p1（摘要）与 PDF p7（Fig. 7a,b） | 原文数值 | 单电池；200 mA/cm²；不是电堆/商业化性能 |

## 4. 时长预算

- 句数：13
- 汉字数：333
- 预计语音时长：90.00 s（按 3.7 字/秒）
- 预计总时长：94.60 s（含句间 0.25 s × 12、片头 0.8 s、片尾 0.8 s）
- 时长预算 85–95 s：PASS（**文字估算**，不是 TTS 实测；实际时长待 M3）

段落时长比例：

| 段落 | 句号 | 预计时长 | 占语音时长 |
|---|---|---:|---:|
| 开场 | L01–L02 | 9.18 s | 10.2% |
| 背景 | L03 | 5.95 s | 6.6% |
| 问题 | L04–L05 | 15.68 s | 17.4% |
| 方案 | L06–L07 | 12.17 s | 13.5% |
| 机制 | L08–L09 | 15.68 s | 17.4% |
| 结果 | L10–L12 | 24.06 s | 26.7% |
| 边界 | L13 | 7.30 s | 8.1% |

与 v001 对比：结果段 30.0% → 26.7%；机制段 16.6% → 17.4%；问题段 15.0% → 17.4%。仍然不是机械套 20/15/45/20，但更接近“问题—方案—机制—结果”的解释片节奏。

## 5. 自动校验实际输出

### 5.1 `python tools/check_evidence.py`（exit 0）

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

### 5.2 `python tools/check_script.py`（exit 0）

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

## 6. 证据类型分布与引用

v002 的 10 个 unique Evidence：

- `review_synthesis`：4（E-001、E-002、E-003、E-006）
- `paper_statement`：1（E-007）
- `mixed`：2（E-008、E-010）
- `direct_measurement`：3（E-009、E-011、E-012）

按来源类型：primary 6 条；review 4 条。两篇综述（S-002、S-003）共享通讯作者，仍不能作为相互独立的验证；方向 A 的一手锚点是 E-007–E-012（S-001，DTLRX6L2）。

## 7. L07–L09 视觉风险

- L07：膜截面示意只展示蛋形大孔与致密结构，WAXS 曲线与 3.6 Å 为标注；必须写“示意图，非严格比例”。
- L08：把孔尺寸、膜厚、水合离子尺寸分成独立标注；水合钒离子 >8.1 Å 与水合质子 4.12 Å 标注“转引”。钒离子交叉受抑制用功能性箭头；质子传输只用示意流线。**禁止**画一个完整水合质子球体挤过 3.6 Å 孔，**禁止**把 3.6 Å 孔画成只挡钒不挡质子的二值筛子。
- L09：只表现作者提出的解释（薄膜厚 + 亲水性有助于减轻小孔对质子传输的不利影响），画面必须标“作者解释”，与实测数据用不同颜色或线型区分；不得把“缩短质子路径”画成已直接观察的微观过程。
- 所有结构示意图均非严格比例；不得制造原论文未证明的微观传输过程。

## 8. 术语发音与 TTS 状态

- `data/pronunciation.json` 共 17 个术语，全部标 `tts_verification_status: pending_audio_test`。
- 纸面读法：VO₂⁺→五价钒离子；VO²⁺→四价钒酰离子；V³⁺→三价钒离子；V²⁺→二价钒离子；NPBI→刚性含萘聚苯并咪唑；Nafion 212→纳菲昂二一二；WAXS→宽角 X 射线散射；Å→埃；µm→微米；Ω·cm²→欧姆平方厘米；mA/cm²→毫安每平方厘米；cm²/h→平方厘米每小时。
- 未调用 Fish Audio；这些只是设计读法，不是实测发音。

## 9. 仍不能确定的研究数据 / 限制

1. E-013 的 [43] Yang et al. 2014、[44] Liu et al. 2017 不在 Zotero 库，0.6/0.3 nm 仅为综述报告值，未独立核验，且不用于 NPBI 特定机制。
2. E-008b 的水合钒 >8.1 Å、E-010a 的水合质子 4.12 Å 是 DTLRX6L2 转引值，原始文献未在 Zotero 库独立核验。
3. E-010b/E-010c 的超薄厚度与亲水性作用是作者解释，不是直接观测。
4. 面积电阻与拉伸强度的详细测试条件主文未列全，指向 SI Table S1 等；本阶段未读取 SI。
5. S-004（KS3Y256J）无主文 PDF，仅登记为文献缺口。
6. TTS 未调用；实际音频时长、实际采样率、术语发音和音色均未知。

## 10. 需要用户确认

| 编号 | 事项 | 状态 |
|---|---|---|
| D1 | 是否采用膜的导电性与选择性权衡作为主题 | 待确认 |
| D2 | 是否采用 90 秒目标时长 | 待确认 |
| D3 | 是否采用浅色教科书工程剖面视觉方向 | 待确认 |
| D4 | 是否认可 v002 旁白全文 | 待确认 |
| D5 | 是否授权 Fish Audio TTS 测试及预算上限 | 待确认；本阶段未调用 TTS |

## 11. 本阶段修改的文件

- `data/script.json`：v001 → v002
- `data/pronunciation.json`：术语表修订，全部加 `tts_verification_status: pending_audio_test`
- `docs/05-narration-script.md`：v002 完整文稿与审阅版
- `docs/06-m2-review.md`：本报告
- `tools/check_script.py`：加强上下文、派生值、显示字段、绝对化措辞、术语状态校验
- `data/evidence.json`、`docs/01-content-brief.md`、`docs/02-evidence-ledger.md`、`docs/00-research-review.md`、`docs/04-m1-acceptance.md`：同步 E-010c（亲水性）与 E-009 派生比值说明；未改变已核实科学事实
