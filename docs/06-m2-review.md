# M2 文案审阅报告（M2 Review）

- 日期：2026-12-23
- 脚本版本：`v001`
- 状态：`pending_user_approval`
- 本阶段边界：只完成 M1 验收收口与 M2 旁白草案；未调用 Fish Audio、未生成 WAV/字幕/分镜/HTML/MP4。

## 1. M1 收尾结果

- `python tools/check_evidence.py`：**PASS**（exit 0）。
- 当前统计：`sources=4`、`evidence_total=13`、`verified_total=12`、`pending_total=0`、`rejected_total=1`、`claim_referenced_verified=12`、`usable_for_content=12`、`unused_verified=0`。
- `E-013` 重新定性：综述原文的 0.6/0.3 nm 表述真实存在；但原始引文 [43] Yang et al. 2014、[44] Liu et al. 2017 不在 Zotero 库，无法独立核验原始数值；E-013 否决的是“直接用于 NPBI@HEP 特定机制解释”的推论（`rejected_object=inference_not_statement`），不是否决综述陈述本身。
- `E-008` / `E-010` 已分层：3.6 Å 为 WAXS 直接测量；水合钒 >8.1 Å、水合质子 4.12 Å 为转引值；超薄厚度补偿为作者解释。
- `E-011` / `E-012` 已加 `source_locations`：E-011 跨 PDF p5/p6/p7；E-012 跨 PDF p1/p7。
- `usable_for_content` 已改为按内容基线实际引用计算（`claim_referenced_verified`），不再取整个 verified 数组长度。
- 详细读数见 `docs/04-m1-acceptance.md`。

## 2. M2 文案总字数与句数

| 项 | 值 |
|---|---:|
| 脚本版本 | `v001` |
| 句数 | 13 |
| 汉字数（仅 `tts_text` 汉字） | 313 |
| 预计语音时长（3.7 字/秒） | 84.59 s |
| 预计总时长（含句间 0.25 s × 12、片头 0.8 s、片尾 0.8 s） | 89.19 s |
| 时长预算（85–95 s） | PASS（估算，不是 TTS 实测） |
| 事实性句数 | 13 |
| 事实性句有 Evidence | 13 / 13 |
| Evidence 覆盖率 | 100% |
| unique Evidence IDs | 10 |
| 公式/单位残留错误 | 0 |
| 无效 Evidence 引用 | 0 |
| rejected / pending 进入脚本 | 0 / 0 |
| 字幕超长错误 | 0 |

自动校验实际输出（`python tools/check_script.py`，exit 0）：

```text
PASS
script_version=v001
lines=13
total_chars=313
section_seconds=hook=8.64s(10.2%) context=5.41s(6.4%) problem=12.71s(15.0%) solution=12.17s(14.4%) mechanism=14.06s(16.6%) result=25.41s(30.0%) boundary=6.22s(7.4%)
factual_lines=13
factual_lines_with_evidence=13
evidence_coverage=100%
unique_evidence_ids=10
formula_errors=0
unit_errors=0
invalid_evidence_refs=0
rejected_evidence_refs=0
pending_evidence_refs=0
evidence_not_in_content_brief=0
subtitle_errors=0
estimated_speech_duration=84.59s
estimated_total_duration=89.19s
duration_budget=PASS
```

## 3. 段落时长比例

| 段落 | 句号 | 估算时长 | 占语音时长 |
|---|---|---:|---:|
| 开场 | L01–L02 | 8.64 s | 10.2% |
| 背景 | L03 | 5.41 s | 6.4% |
| 问题 | L04–L05 | 12.71 s | 15.0% |
| 方案 | L06–L07 | 12.17 s | 14.4% |
| 机制 | L08–L09 | 14.06 s | 16.6% |
| 结果 | L10–L12 | 25.41 s | 30.0% |
| 边界 | L13 | 6.22 s | 7.4% |

说明：通用 explainer 模板是问题 20% / 方案 15% / 机制 45% / 回报 20%。本片 90 秒内要容纳“原理—膜功能—结构—两个性能—边界”，结果段占比偏高（30.0%），开场+背景+问题合计 31.6%；这是为课堂理解做的调整，不是机械套模板。若用户希望更接近 20/15/45/20，可在 M2 审阅时删减 L10–L12 中的一项性能指标并重写。

## 4. 使用的证据类型分布

10 个 unique Evidence 的 `evidence_basis`：

| 类型 | 数量 | Evidence |
|---|---:|---|
| `review_synthesis` | 4 | E-001、E-002、E-003、E-006 |
| `paper_statement` | 1 | E-007 |
| `mixed` | 2 | E-008、E-010 |
| `direct_measurement` | 3 | E-009、E-011、E-012 |

按 source_type：`primary` 6 条（E-007、E-008、E-009、E-010、E-011、E-012）；`review` 4 条（E-001、E-002、E-003、E-006）。两篇综述共享通讯作者，不能视为独立验证；方向 A 的一手锚点是 E-007–E-012（DTLRX6L2）。

## 5. 删除了哪些候选主张及原因

| 候选 | 处理 | 原因 |
|---|---|---|
| E-001 的“>10 000 次、10–20 年”寿命数字 | 不进入旁白，仅保留“两个钒溶液罐”的系统组成 | 90 秒内与膜的两难主线关系弱；避免堆背景数字 |
| E-004 的扩散/对流/迁移与 15 nm 设计建议 | 不进入旁白 | 机制细节过多，会把 90 秒片拖成综述；L04 只保留“膜挡住钒离子” |
| E-005 的 Nafion 500–1000 USD/m² 价格 | 不进入旁白 | 价格是综述引文，且 90 秒内不是必要因果；避免用成本数字替代机制 |
| C1 中“功率与容量解耦” | 不进入旁白 | 对课堂主线非必需；保留“两个罐子”直观场景即可 |
| 多条性能指标同时堆叠 | 删除 CE 的口播，只保留画面显示 | 避免 L12 一句话读四个数字；EE 与 500 圈是主线结果，CE 留在屏幕 |

## 6. 术语发音风险

| 术语 | 风险 | 当前处理 |
|---|---|---|
| `VO₂⁺` / `VO²⁺` | 两者字形接近，TTS 容易读混 | 旁白不直接读化学式，只读“五价/四价”；术语表强制映射 |
| `NPBI` | 全称“刚性含萘聚苯并咪唑”较长，TTS 可能停顿或吞字 | 首现读全称，后续用“这种膜”指代；M3 必须试听 |
| `Nafion 212` | “纳菲昂二一二”听起来像数字串 | 统一读法；首次出现可稍慢 |
| `WAXS` | 字母缩写不适合中文口播 | 读“宽角 X 射线散射” |
| `2.28×10⁻⁷` | 精确科学计数法口播过长 | 画面保留精确值，旁白说“十的负七次方量级” |
| `Ω·cm²`、`mA/cm²`、`cm²/h` | 单位符号直接读会不自然 | 全部转为中文单位读法；`tts_text` 不含符号 |
| `CE` / `EE` | 英文缩写 | 画面保留；旁白读“库仑效率/能量效率” |

## 7. 需要用户确认的内容选择

| 编号 | 事项 | 当前状态 |
|---|---|---|
| D1 | 是否正式采用方向 A（膜的导电性与选择性权衡） | 待确认；当前只是工作假设 |
| D2 | 是否以 90 秒为目标 | 待确认；当前只是创作预算 |
| D3 | 是否采用浅色教科书工程剖面视觉方向 | 待确认 |
| D4 | 是否认可这版旁白的内容深度与叙事顺序 | 待确认；可要求增删技术细节或调整段落比例 |
| D5 | Fish Audio 付费授权、模型与预算上限 | 待确认；本阶段未调用 TTS |

## 8. 下一步

M2 只交付草案，不进入动画。若用户确认 D1–D4，下一阶段建议 M3：Fish Audio 最小化合成测试（单句、3 个音色候选、`s2.1-pro`、预算上限 $0.10），必须先获得明确的付费调用授权；M3 通过后再做全量配音与时间轴。
