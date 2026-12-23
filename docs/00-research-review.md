# 研究报告审阅与口径修正（M1）

- 日期：2026-12-23
- 阶段：M1 — 科研证据库建设与内容基线
- 审阅对象：`reports/20261223-钒前沿动画-研究结论与执行方案.md`
- 本阶段边界：只做证据建设与文档修正；未创建动画、分镜、旁白脚本，未调用 TTS，未渲染。

## 1. 结论

原研究报告的技术路线与证据框架基本成立，但存在 4 类必须在本阶段修正的问题：

1. 科学口径错误：原报告把 `VO₂⁺`（五价）错写成四价，并因此把 `VO²⁺`（四价）的术语暴露在歧义中；NPBI 被简化成泛称“聚苯并咪唑”；孔结构 3.6 Å 的来源与“孔壁厚度”混用；膜传输机制被过度简化。
2. 技术设计假设：把 Fish Audio 返回 48 kHz WAV 当作既成事实。
3. 时间轴模型：把“有意留白”和“时间轴错误”混成同一判据。
4. 验收逻辑：要求整个证据数组 `verified` 比例 100%，与保留 `rejected` 否决记录冲突。

以上问题已在本文件逐条记录，并在 `reports/20261223-钒前沿动画-研究结论与执行方案.md` 与 `docs/01-content-brief.md` 中同步修正。本阶段未改变任何方向性决策：方向 A、90 秒、视觉方向、TTS 付费授权仍待用户确认。

## 2. 已发现的科学口径错误与修正

### 2.1 钒氧化态与化学式映射

原报告在 TTS 发音表里把 `VO₂⁺` 误写为四价（正确应为五价）。

修正后的统一映射（写入 `docs/01-content-brief.md` 并纳入 `tools/check_evidence.py` 自动检查）：

| 物种 | 电荷平衡 | 钒氧化态 | 标准术语 | 备注 |
|---|---|---|---|---|
| V²⁺ | 单原子离子 | +2（二价） | 二价钒离子 / V(II) | VRFB 负极还原态 |
| V³⁺ | 单原子离子 | +3（三价） | 三价钒离子 / V(III) | VRFB 负极氧化态 |
| VO²⁺ | V + (−2) = +2 | +4（四价） | 四价钒、钒酰离子（vanadyl）/ V(IV) | VRFB 正极还原态 |
| VO₂⁺ | V + 2×(−2) = +1 | +5（五价） | 五价钒、二氧钒(V)离子 / V(V) | VRFB 正极氧化态 |

电极半反应核对：

- 正极：`VO₂⁺ + 2H⁺ + e⁻ ⇌ VO²⁺ + H₂O`，V(V) ⇌ V(IV)。
- 负极：`V³⁺ + e⁻ ⇌ V²⁺`，V(III) ⇌ V(II)。

证据来源：`S-002`（ILPL5IPG）PDF p2 原文给出正极 `VO₂⁺`（五价）/`VO²⁺`（四价）、负极 `V³⁺`（三价）/`V²⁺`（二价）电对（见 `E-002`）；同文 PDF p5 称 `Tetravalent vanadium ions (VO²⁺) are used to perform ion permeation tests...`，与 `VO²⁺` 的四价映射一致。未使用模型记忆补写，均落到论文原文。

### 2.2 NPBI 的真实含义

回到一手论文 `DTLRX6L2`（DOI `10.1007/s12209-025-00435-3`）核验：

- 首次出现位置：PDF p1 摘要（印刷 p320）—— `rigid naphthalene-containing polybenzimidazole (NPBI)`；PDF p2（印刷 p321）引言再次给出同一全称。
- 英文全称：**rigid naphthalene-containing polybenzimidazole**。
- 材料组成：含萘环的聚苯并咪唑（论文用 `¹H NMR` 与 `FT-IR` 证实萘环引入与苯并咪唑结构，PDF p2）。
- 制备方法：常规 NIPS（非溶剂诱导相分离）；通过调节溶剂/非溶剂交换，使用不同非溶剂浴 water、IPA（异丙醇）、n-heptane（HEP），对应样品 NPBI@Water、NPBI@IPA、NPBI@HEP（PDF p2–3）。论文称 NPBI 聚合物按先前报道路线调整合成（Fig. S1，[28]）；合成细节在 SI，未在主文展开。
- 1.4 µm 指什么：NPBI@HEP 膜的**厚度**（截面 FIB-SEM 观察，PDF p3 图 2e,f；作者称其为当时 NIPS 法制备的最薄多孔膜）。
- 3.6 Å 指什么：由 WAXS 散射峰 `Q ≈ 1.74 Å⁻¹` 推算的**孔尺寸**，位于蛋形大孔之间的致密结构中（PDF p5，Fig. 4b）；不是“孔壁厚度”。
- 463.54 MPa：NPBI@HEP 的**拉伸强度**（stress–strain 曲线，PDF p3，Fig. 3a；对照 Nafion 212 为 24.20 MPa，约 20 倍）；主文未给应变速率等详细测试条件（可在 SI）。
- 2.28×10⁻⁷ cm²/h：NPBI@HEP 的 **VO²⁺ 渗透率**（常规渗透池 permeation cell，PDF p5，Fig. 4a；对照 Nafion 212 为 6.01×10⁻⁵ cm²/h）；是渗透率，不是电导率。
- 0.015 Ω·cm²：NPBI@HEP 的**面积电阻**（AR，Fig. 5b–e；PDF p5 给出 0.015，PDF p6 给出 Nafion 212 0.08 并称是已报道 VFB 最低值，PDF p7 结论称约低 5 倍）；主文未给测试温度/电解液等细节，详细值见 SI Table S1（主文提及，未读取 SI）。

原报告曾把 NPBI 写作 `聚苯并咪唑`，并曾把 3.6 Å 写作“孔壁 3.6 Å”。修正为：

- NPBI 只能写论文原义“含萘聚苯并咪唑（rigid naphthalene-containing polybenzimidazole）”，不能当作通用 PBI 缩写。
- 3.6 Å 是致密区孔尺寸，引用处统一写“致密孔约 3.6 Å”。

### 2.3 孔道传输机制

原报告里“孔小所以只让质子过”的简化必须废弃。核验一手论文 PDF p5 原文：

- 3.6 Å 孔小于水合钒离子（`> 8.1 Å`），也小于水合质子（`4.12 Å`）。
- 作者原话：`even though the 3.6-Å pores are smaller than hydrated protons (4.12 Å), the ultralow thickness of NPBI@HEP can remedy this negative effect on proton transport. Fast proton transport can also be realized across the 1.4-μm-thick NPBI@HEP.`
- 同页指出 NPBI 多孔膜吸水率高于 Nafion 212（13.62%），亲水性高，`can accelerate proton transport`。

因此必须区分：

| 类别 | 内容 | 证据 |
|---|---|---|
| 直接测量/表征 | WAXS 推得孔约 3.6 Å；膜厚 1.4 µm（FIB-SEM）；VO²⁺ 渗透率 2.28×10⁻⁷ cm²/h；面积电阻 0.015 Ω·cm²；单电池 CE/EE/循环 | `E-007`、`E-008`、`E-009`、`E-011`、`E-012` |
| 引用文献值 | 水合钒离子 >8.1 Å、水合质子 4.12 Å 来自综述引文 [26, 33] | `E-008`、`E-010` |
| 作者解释 | 超薄厚度弥补 3.6 Å 孔小于水合质子的影响；亲水性吸水促进质子传输 | `E-010`（`confidence: medium`） |

直接观测的是孔尺寸、渗透率和面积电阻；“为什么质子仍能快速通过”是作者基于这些结果提出的解释，不是对膜内质子传输路径的实时观测。旁白必须保留“孔小 + 膜薄（1.4 µm）”双条件，不得表述为“孔径只筛掉钒离子、放行质子”。

### 2.4 其他科学问题

1. **0.6/0.3 nm 综述口径的用途否决**：`S-003`（RYNSZHCP）PDF p3 原文确实称钒离子半径 `>0.6 nm`、载流离子 `H⁺, H₃O⁺, SO₄²⁻, HSO₄⁻` 半径 `<0.3 nm`，并以此解释离子筛分（Fig. 1d）。该原始引文 [43]/[44] 不在 Zotero 库，无法独立核验原始数值；该一般性尺寸对比也不能直接用于解释 `NPBI@HEP` 的 3.6 Å 孔 + 1.4 µm 超薄厚度 + 作者解释。`E-013` 否决的是“直接用于 NPBI 特定机制”的推论（`rejected_object=inference_not_statement`），不是综述陈述本身；`source_statement_verified=true`，`independent_source_verified=false`。不得用于旁白。
2. **两篇综述不是相互独立的证据**：`S-002`（ILPL5IPG）与 `S-003`（RYNSZHCP）共享通讯作者（Hongxia Wang；S-003 另有 Jiaye Ye）。两者可作综述共识，但不能当作两条独立验证；一手锚点只用 `S-001`（DTLRX6L2）。
3. **综述引文与实验测量的边界**：Nafion 膜 500–1000 USD/m²（`E-005`）来自 `S-003` 引文 [60]，不是论文实测；15 nm 孔径设计建议（`E-004`）来自综述引文 [48]。台账中已写入 `conditions`。
4. **原报告证据表页码修正**：面积电阻对比原报告标 `PDF p7`，实际 0.015 在 PDF p5、0.08 在 PDF p6、约 5 倍在 PDF p7；已在报告修正。原报告 E-006 把多个测量合并一行且无实验条件，现拆为 `E-008`、`E-009`、`E-011`、`E-012`，分别带条件。
5. **原报告 E-002 氧化态对表述已补全**：改为正极 `VO₂⁺(V)/VO²⁺(IV)`、负极 `V³⁺(III)/V²⁺(II)`。

## 2.5 M1 收口复核（2026-12-23 补记）

- **E-013 重新定性**：`RYNSZHCP` PDF p3 的 0.6/0.3 nm 表述确实存在，已核对原文；其参考文献 [43] Yang et al. 2014（DOI `10.1016/j.memsci.2013.08.048`）与 [44] Liu et al. 2017（DOI `10.1002/celc.201700244`）均不在 Zotero 库，无法独立核验原始数值。E-013 现在否决的是“把该一般性尺寸对比直接用于解释 NPBI@HEP 特定机制”的推论（`rejected_object=inference_not_statement`），不是否决综述陈述本身；`source_statement_verified=true`，`independent_source_verified=false`，`usage_scope=not_applicable_to_npbi_specific_mechanism`。
- **E-008 分层**：`E-008a` 是 WAXS 峰推算 3.6 Å 的 `direct_measurement`；`E-008b` 是水合钒离子 >8.1 Å 的 `cited_literature_value`，`independent_source_verified=false`。
- **E-010 分层**：`E-010a` 是水合质子 4.12 Å 的 `cited_literature_value`；`E-010b` 是“超薄厚度补偿小孔阻力”的 `author_interpretation`；`E-010c` 是“亲水性/吸水率促进质子传输”的 `author_interpretation`；三条均 `independent_source_verified=false`（引用/解释，不是独立验证）。
- **E-011 / E-012 跨页定位**：E-011 增加 PDF p5、p6、p7 三处 `source_locations`（0.015 Ω·cm²、Nafion 0.08 Ω·cm²、约低 5 倍）；E-012 增加 PDF p1 摘要与 p7 Fig. 7 两处 `source_locations`（CE/EE、500 圈）。
- **检查脚本统计口径**：`usable_for_content` 改为按内容基线实际引用的 unique verified 计算（`claim_referenced_verified`），不再直接取整个 verified 数组长度；并新增 `verified_total`、`pending_total`、`rejected_total`、`unused_verified`。
- **实际验收**：2026-12-23 运行 `python tools/check_evidence.py` 返回 PASS；`verified_total=12`、`pending_total=0`、`rejected_total=1`、`claim_referenced_verified=12`、`usable_for_content=12`。详见 `docs/04-m1-acceptance.md`。

## 3. 已修正的技术设计问题与边界

### 3.1 TTS 采样率

原报告把“请求 Fish Audio 输出 48 kHz WAV”写成既定事实并进入验收（`3/3 pcm_s16le、48 kHz`）。但 Fish Audio 端点的实际返回格式与采样率从未调用验证，不能预设。修正后的口径（已同步到报告）：

| 概念 | 口径 |
|---|---|
| API 请求采样率 | 请求参数（如 `sample_rate: 48000`）只是期望值，服务端可返回其他采样率 |
| API 实际返回采样率 | 以响应音频文件实际头信息/解码结果为准，用 `ffprobe`/`wave` 实测记录，允许 44.1 kHz 等 |
| 本地原始 WAV | 保留服务端返回的原始格式与采样率，不修改文件头伪造采样率 |
| 最终旁白母版 | 由原始 WAV 经本地重采样生成 48 kHz（如需 48 kHz）母版 |
| 最终 AAC | 以 48 kHz 编码（或按实际交付规格记录） |

### 3.2 时间轴数据模型

原报告同时要求“句间预留 0.25 秒”与“句子覆盖无重叠、无空隙”，并把 `gap=0` 当验收阈值；这会把有意留白误判为错误。修正后必须区分三层区间：

| 字段 | 含义 |
|---|---|
| `speech_start_sample` / `speech_end_sample` | 该句语音（有效发声）在母版时间轴上的起止采样；语音之间不允许重叠，按顺序递增 |
| `clip_start_sample` / `clip_end_sample` | 该句音频片段（含首尾静音或裁剪后片段）在母版中的起止采样；片段之间不允许重叠 |
| `gap_after_samples` | 该句片段结束到下一句片段开始之间的显式静音间隔采样数，允许 ≥0；片头 lead-in、片尾 tail 另记录 |
| `start_frame` / `end_frame` | 由采样位置换算到 30 fps 帧边界的起止帧；量化误差 ≤1 帧 |

时间轴验收口径：

- 语音区间（speech）无重叠、按顺序、不倒退。
- 片段区间（clip）无重叠；`gap_after_samples` 必须写入而非默认为 0；有意留白是合法数据，不判错。
- 片头 lead-in、片尾 tail 单独记录，不从总时长里“消失”。
- 总帧数覆盖到片尾结束帧。

### 3.3 证据状态统计

原报告要求“证据行 ≥8；`verification_status=verified` 比例 100%；M1 验收”与保留 `rejected` 否决记录冲突。修正为分别报告：

- `verified` 数量、`pending` 数量、`rejected` 数量；
- `usable_for_content` = 可用于内容基线的 verified 数量；
- 通过条件：`usable_for_content ≥ 8`；进入内容基线的证据全部为 `verified`；`pending` 不得进入内容基线；`rejected` 不得进入旁白；不再要求整个数组 verified 比例 100%。

## 4. 尚未解决的问题

1. **TTS 合成端点未验证**：Fish Audio `/v1/tts` 从未调用；实际返回格式/采样率、中文术语发音、音色选择均未知。需用户授权后才能做 M3 smoke。
2. **方向、时长、视觉未获批准**：方向 A 只是工作假设；90 秒只是推荐值；浅色教科书工程剖面只是推荐方向；D1–D3 仍待用户确认。
3. **`KS3Y256J` 主文缺失**：仅元数据；库内 `DBNEJBZK` 只是 SI，不能替代主文。方向 A 不使用该文，已登记为 `S-004`（`full_text_verified: false`）。
4. **NPBI 合成细节在主文之外**：合成路线见 Fig. S1 / SI [28]，主文未展开；若后续需要讲合成，须补读 SI。
5. **部分测试条件未在主文详列**：拉伸测试（463.54 MPa）与面积电阻（0.015 Ω·cm²）的温度、电解液、设备参数在主文未列全，论文指向 SI（Table S1 等）。未读 SI 前不得补写条件。
6. **其他钒前沿文献缺口**：Zotero 库为 VRFB 膜专题库（25 条，其中仅 3–4 篇有全文）；如扩展为正式片或换方向 B，需补一手文献。

## 5. 本阶段实际核验的文献

| source_id | Zotero key | DOI | 本阶段实际读取页 | 核验结论 |
|---|---|---|---|---|
| S-001 | DTLRX6L2 | 10.1007/s12209-025-00435-3 | PDF p1–p10（全文） | 一手研究全文可读；摘录逐句核对 |
| S-002 | ILPL5IPG | 10.1002/adma.202402090 | PDF p1、p2、p3、p5（另提取全文核对关键词） | 综述全文可读；引用段落逐句核对 |
| S-003 | RYNSZHCP | 10.1007/s40820-025-01736-x | PDF p1、p3、p7（另提取全文核对关键词） | 综述全文可读；引用段落与 rejected 记录逐句核对 |
| S-004 | KS3Y256J | 10.1038/s41467-026-70872-8 | 无（仅元数据；无 PDF 附件） | 主文缺失，未用作证据；仅登记缺口 |

核验工具：Zotero MCP（`zotero_get_item_metadata`、`zotero_get_item_children`、`zotero_read_pdf_pages`、`zotero_get_attachment_path`）与本地 `pdftotext -layout` 全文提取交叉核对。

## 6. 仍需用户确认的决策

以下均未在本阶段被批准，继续保持待确认：

| 编号 | 决策 | 当前状态 |
|---|---|---|
| D1 | 样片主题是否采用方向 A（膜的导电性与选择性权衡） | 待确认；本阶段仅按方向 A 建立提案 |
| D2 | 样片时长是否采用 90 秒 | 待确认 |
| D3 | 视觉方向是否采用浅色教科书工程剖面 + 钒四色 | 待确认 |
| D4 | Fish Audio 付费合成授权、模型与预算上限 | 待确认；本阶段未调用任何 API |
| D5 | 是否补充独立一手文献（如 `SS5V9MGT` 等） | 待确认 |
| D6 | MP4/WAV 是否进 Git 或 Release 附件 | 待确认 |
| D7 | 字幕与背景音乐取舍 | 待确认 |

本阶段证据与数据文件：`data/sources.json`、`data/evidence.json`；校验脚本：`tools/check_evidence.py`；内容提案：`docs/01-content-brief.md`；台账：`docs/02-evidence-ledger.md`；课堂标准：`docs/03-classroom-standards.md`。
