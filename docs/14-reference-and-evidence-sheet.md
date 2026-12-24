# 科学引用与证据来源表（M10）

- 日期：2026-12-24
- 适用：课堂动画《钒前沿动画 · 全钒液流电池的膜》（脚本 v004）与一页式讲义
- 生成方式：`python tools/build_references.py`（读取 `data/sources.json`、`data/evidence.json`、`data/script.json`；页码/图表取自证据台账，不靠记忆补写）
- 本表只列已核验且用于本动画的来源（S-001、S-002、S-003）；未通过全文核验的文献不作为依据。

## 1. 正式参考文献

**[S-001]** Yan, Jingkun; Yuan, Xianzhi; Liang, Zhenxing; Lu, Wenjing; Li, Xianfeng. A Stable Ultrathin Porous Membrane based on Rigid Polymer by Phase Separation for Flow Batteries. Transactions of Tianjin University, 2025, 31(3): 320–329. DOI: 10.1007/s12209-025-00435-3

- 类型：一手研究论文（本片核心锚点）；期刊信息：Transactions of Tianjin University, 31(3):320-329；全文核验：是

**[S-002]** Ye, Jiaye; Xia, Lu; Li, Huiyun; De Arquer, F. Pelayo Garcia; Wang, Hongxia. The Critical Analysis of Membranes toward Sustainable and Efficient Vanadium Redox Flow Batteries. Advanced Materials, 2024, 36(28): 2402090. DOI: 10.1002/adma.202402090

- 类型：综述；期刊信息：Advanced Materials, 36(28):2402090；全文核验：是

**[S-003]** Huynh, Tan Trung Kien; Yang, Tong; P S, Nayanthara; Yang, Yang; Ye, Jiaye; Wang, Hongxia. Construction of High-Performance Membranes for Vanadium Redox Flow Batteries: Challenges, Development, and Perspectives. Nano-Micro Letters, 2025, 17: 260. DOI: 10.1007/s40820-025-01736-x

- 类型：综述；期刊信息：Nano-Micro Letters, 17:260；全文核验：是

## 2. 成片口播内容与出处（逐句）

| 句号 | 成片内容摘要（tts_text） | 证据 ID | 来源 | 证据台账定位（PDF 页 / 印刷页 / 图表） | 性质 |
|---|---|---|---|---|---|
| L01 | 全钒液流电池，能量储存在钒电解液里。 | E-001 | S-002 | PDF p1 / 印刷 p2402090 (1 of 24) / Figure 1a; text p.1 | 综述归纳 |
| L02 | 同一种钒，靠氧化态变化储存和释放电能。 | E-002 | S-002 | PDF p2 / 印刷 p2402090 (2 of 24) / text p.2; Figure 1c | 综述归纳 |
| L03 | 正极液是五价和四价钒，负极液是三价和二价钒。 | E-002 | S-002 | PDF p2 / 印刷 p2402090 (2 of 24) / text p.2; Figure 1c | 综述归纳 |
| L04 | 正负极液隔着膜：既要抑制钒离子交叉，又要让质子通过，维持电荷平衡。 | E-003 | S-003 | PDF p1 / 印刷 pPage 1 of 37 (Nano-Micro Lett. 17:260) / Abstract; text p.1 | 综述归纳 |
| L05 | 但膜要抑制钒离子交叉，又要保持质子传导，往往难以兼得。 | E-006 | S-003 | PDF p7 / 印刷 pPage 7 of 37 (Nano-Micro Lett. 17:260) / text p.7 | 综述归纳 |
| L06 | 2025 年，研究者用刚性含萘聚苯并咪唑，做出超薄多孔膜。 | E-007 | S-001 | PDF p1 / 印刷 p320 / Abstract; text p.320 | 论文陈述（材料/定义） |
| L07 | 大孔间是致密结构，宽角 X 射线散射估算孔径约三点六埃。 | E-008 | S-001 | PDF p5 / 印刷 p324 / Fig. 4b; text p.324 | 混合（见分量） |
| L08 | 转引的水合离子尺寸，都大于三点六埃的致密孔；膜厚仅一点四微米。 | E-008 | S-001 | PDF p5 / 印刷 p324 / Fig. 4b; text p.324 | 混合（见分量） |
| L08 | 转引的水合离子尺寸，都大于三点六埃的致密孔；膜厚仅一点四微米。 | E-010 | S-001 | PDF p5 / 印刷 p324 / text p.324 | 混合（见分量） |
| L09 | 作者认为，超薄膜厚度和较高亲水性，有助于减轻小孔对质子传输的不利影响。 | E-010 | S-001 | PDF p5 / 印刷 p324 / text p.324 | 混合（见分量） |
| L10 | 四价钒酰离子渗透率，约为纳菲昂二一二的二百六十四分之一。 | E-009 | S-001 | PDF p5 / 印刷 p324 / Fig. 4a; text p.324 | 一手实测（本文测量） |
| L11 | 面积电阻零点零一五欧姆平方厘米，约为纳菲昂二一二的五分之一。 | E-011 | S-001 | PDF p5 / 印刷 p324 (also p.325-326) / Fig. 5b–f; text p.324-326 | 一手实测（本文测量） |
| L12 | 单电池在二百毫安每平方厘米下，能量效率百分之八十一点七二，稳定循环五百圈。 | E-012 | S-001 | PDF p1 / 印刷 p320 (also p.326) / Abstract; Fig. 7a,b (p.326) | 一手实测（本文测量） |
| L13 | 这只是单电池结果；作者解释待验证，电堆和长期运行待检验。 | E-012 | S-001 | PDF p1 / 印刷 p320 (also p.326) / Abstract; Fig. 7a,b (p.326) | 一手实测（本文测量） |
| L13 | 这只是单电池结果；作者解释待验证，电堆和长期运行待检验。 | E-010 | S-001 | PDF p5 / 印刷 p324 / text p.324 | 混合（见分量） |

## 3. 证据台账全表（可用条目）

| 证据 ID | 主题 | 数值 / 要点 | 来源 | 定位 | 性质 | 用于句号 |
|---|---|---|---|---|---|---|
| E-001 | VRFB 技术特性与寿命 | >10000 cycles; 10-20 years cycles; years | S-002 | PDF p1 / 印刷 p2402090 (1 of 24) / Figure 1a; text p.1 | 综述归纳 | L01 |
| E-002 | 钒氧化还原电对 | — | S-002 | PDF p2 / 印刷 p2402090 (2 of 24) / text p.2; Figure 1c | 综述归纳 | L02, L03 |
| E-003 | 膜在 VRFB 中的作用 | — | S-003 | PDF p1 / 印刷 pPage 1 of 37 (Nano-Micro Lett. 17:260) / Abstract; text p.1 | 综述归纳 | L04 |
| E-004 | 钒离子交叉机制与后果 | 15 nm | S-003 | PDF p3 / 印刷 pPage 3 of 37 (Nano-Micro Lett. 17:260) / text p.3 | 综述归纳 | （未进入最终口播） |
| E-005 | Nafion 膜成本 | 500-1000 USD/m² | S-003 | PDF p7 / 印刷 pPage 7 of 37 (Nano-Micro Lett. 17:260) / text p.7 | 综述归纳 | （未进入最终口播） |
| E-006 | 膜的导电性—选择性权衡 | — | S-003 | PDF p7 / 印刷 pPage 7 of 37 (Nano-Micro Lett. 17:260) / text p.7 | 综述归纳 | L05 |
| E-007 | NPBI 的定义与膜结构制备 | — | S-001 | PDF p1 / 印刷 p320 / Abstract; text p.320 | 论文陈述（材料/定义） | L06 |
| E-008 | 3.6 Å 致密孔与钒离子尺寸 | 3.6 Å | S-001 | PDF p5 / 印刷 p324 / Fig. 4b; text p.324 | 混合（见分量）（E-008a=一手实测（本文测量）；E-008b=论文转引文献值（非本文实测）） | L07, L08 |
| E-009 | NPBI@HEP 的 VO²⁺ 渗透率 | 2.28e-7 cm²/h | S-001 | PDF p5 / 印刷 p324 / Fig. 4a; text p.324 | 一手实测（本文测量） | L10 |
| E-010 | 水合质子尺寸与作者对质子传导的解释（超薄厚度 + 亲水性） | 4.12 Å | S-001 | PDF p5 / 印刷 p324 / text p.324 | 混合（见分量）（E-010a=论文转引文献值（非本文实测）；E-010b=作者解释（非直接观测）；E-010c=作者解释（非直接观测）） | L08, L09, L13 |
| E-011 | NPBI@HEP 面积电阻与 Nafion 212 对比 | 0.015 Ω·cm² | S-001 | PDF p5 / 印刷 p324 (also p.325-326) / Fig. 5b–f; text p.324-326 | 一手实测（本文测量） | L11 |
| E-012 | NPBI@HEP 单电池性能 | 98.57 (CE); 81.72 (EE); 500 % (CE); % (EE); cycles | S-001 | PDF p1 / 印刷 p320 (also p.326) / Abstract; Fig. 7a,b (p.326) | 一手实测（本文测量） | L12, L13 |

### 3.1 派生值（由原文数值计算，不是论文直接给出的数字）

| 派生量 | 公式 | 数值 | 来源 |
|---|---|---:|---|
| Nafion 212 / NPBI@HEP 的 VO²⁺ 渗透率比 | 6.01×10⁻⁵ ÷ 2.28×10⁻⁷ | 263.6 ≈ 264（约 1/264） | 由 E-009 两个原文数值计算；论文未直接给出该倍数 |
| Nafion 212 / NPBI@HEP 的面积电阻比 | 0.08 ÷ 0.015 | 5.33 ≈ 5（NPBI 约为对照 1/5） | 由 E-011 两个原文数值计算；论文表述 approximately five times lower |

### 3.2 已否决/未使用的证据（不进入成片与讲义）

| 证据 ID | 内容 | 处置 |
|---|---|---|
| E-013 | 水合钒/载流离子尺寸简化口径（已否决） | `rejected`：来源陈述真实性：已在 RYNSZHCP PDF p3 核实原文存在。原始数值独立核验：false（[43]/[44] 不在 Zotero 库）。用途：不得用于当前样片的 NPBI 特定机制解释。 |

说明：S-004（`Balanced-state electrolytes overcome crossover in vanadium redox flow batteries`）在 Zotero 中仅有元数据、缺主文全文（`full_text_verified=false`），**不是**本动画的证据来源，不在正式参考文献之列，也不用于课堂讲义。两篇综述（S-002、S-003）共享通讯作者，不构成相互独立验证；方向 A 的一手数据锚点是 S-001。

## 4. 科学边界（引用与使用这些数字时必须同时说明）

1. NPBI 全称是 rigid naphthalene-containing polybenzimidazole（刚性含萘聚苯并咪唑），不是泛指的普通 PBI。
2. 3.6 Å 是 WAXS（宽角 X 射线散射，散射矢量 Q ≈ 1.74 Å⁻¹）对致密结构孔尺寸的推算值，不是孔壁厚度，也不是直接电镜成像。
3. 1.4 µm 是 NPBI@HEP 膜厚。
4. 水合钒离子 >8.1 Å 属于论文转引数据（引文 [26,33]），不是本文直接测量。
5. 水合质子 4.12 Å 属于论文转引数据，不是本文直接测量。
6. 3.6 Å 甚至小于转引的水合质子尺寸（4.12 Å），因此不能把该结构解释成“只挡钒、放质子”的简单孔径筛分机制。
7. 超薄膜厚度与较高亲水性有助于减轻小孔对质子传输的不利影响——这是作者提出的解释，不是直接观测到的完整微观传输路径。
8. VO²⁺ 渗透率（2.28×10⁻⁷ cm²/h）不是电导率。
9. 0.015 Ω·cm² 与 0.08 Ω·cm² 是面积电阻（AR），不是质子电导率。
10. CE 98.57%、EE 81.72%、500 圈来自单电池、200 mA/cm² 条件下的测试结果（论文报告）。
11. 不得把单电池结果外推为工业电堆、商业化性能或长期运行已经得到验证。

## 5. 引用格式提示（课堂/作业里引用时）

- 引用具体数字（如 2.28×10⁻⁷ cm²/h、0.015 Ω·cm²、CE 98.57%、EE 81.72%）时请引 S-001，并保留条件（VO²⁺、常规渗透池、NPBI@HEP 1.4 µm；200 mA/cm² 单电池）。
- 引用“选择性与质子传导往往存在权衡”“膜的三项作用”等背景时引 S-002 / S-003，并注明是综述。
- 约 1/264 与约 1/5 是派生比值，引用时应写“根据 S-001 数据计算”，不要写成论文直接结论。
- 转引值（>8.1 Å、4.12 Å）应标注“转引自 S-001 所引文献”或直接引 S-001 并说明是转引。
