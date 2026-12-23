# 科研证据台账（M1）

- 日期：2026-12-23
- 对应结构化数据：`data/evidence.json`、`data/sources.json`
- 校验脚本：`tools/check_evidence.py`
- 统计口径：`verified` 12 条；`pending` 0 条；`rejected` 1 条；`usable_for_content` 12 条；`rejected` 记录保留但不进入内容基线与旁白。

## 1. 文献来源

| source_id | Zotero item key | 标题 | 作者 | 年份 | DOI | 类型 | 全文核验 | 附件 key |
|---|---|---|---|---|---|---|---|---|
| S-001 | DTLRX6L2 | A Stable Ultrathin Porous Membrane based on Rigid Polymer by Phase Separation for Flow Batteries | Yan, Jingkun; Yuan, Xianzhi; Liang, Zhenxing; Lu, Wenjing; Li, Xianfeng | 2025 | 10.1007/s12209-025-00435-3 | primary | 是（PDF 10 页全文） | YZ6Q828E |
| S-002 | ILPL5IPG | The Critical Analysis of Membranes toward Sustainable and Efficient Vanadium Redox Flow Batteries | Ye, Jiaye; Xia, Lu; Li, Huiyun; De Arquer, F. Pelayo Garcia; Wang, Hongxia | 2024 | 10.1002/adma.202402090 | review | 是（PDF 24 页，核验 p1/p2/p3/p5） | YBNF2YXA |
| S-003 | RYNSZHCP | Construction of High-Performance Membranes for Vanadium Redox Flow Batteries: Challenges, Development, and Perspectives | Huynh, Tan Trung Kien; Yang, Tong; P S, Nayanthara; Yang, Yang; Ye, Jiaye; Wang, Hongxia | 2025 | 10.1007/s40820-025-01736-x | review | 是（PDF 37 页，核验 p1/p3/p7） | 87A9VBDB |
| S-004 | KS3Y256J | Balanced-state electrolytes overcome crossover in vanadium redox flow batteries | Wang, Zhenyu; Guo, Zixiao; Wang, Tianshuai; Li, Yiju; Sun, Jing; Shen, Jiadong; Ren, Jiayou; Xu, Xiaosa; Li, Jin; Lei, Yuan; Fan, Xinzhuang; Zhao, Tianshou | 2026 | 10.1038/s41467-026-70872-8 | primary | 否（无 PDF 附件，仅元数据；不用于方向 A） | — |

说明：S-002 与 S-003 共享通讯作者（Hongxia Wang；S-003 另有 Jiaye Ye），不能当作两条独立验证；S-001 是方向 A 的唯一一手研究来源。S-004 的 SI 条目 DBNEJBZK（附件 DP6PECQP）不作为主文替代，也不作为证据来源。

## 2. 证据列表（按 evidence_id 排序）

### E-001 — VRFB 技术特性与寿命（verified，confidence: medium）

- 主张：全钒液流电池（VRFB）具备长循环寿命（>10 000 次、10–20 年）、非易燃水系电解液带来的本征安全性，以及功率与容量解耦的技术特征。
- 数值 / 单位：`>10000 cycles; 10-20 years`
- 条件：综述引用的 VRFB 典型技术优势（Figure 1a），为领域概括值，不是单一实验读数。
- 来源：S-002（ILPL5IPG），DOI `10.1002/adma.202402090`
- 定位：PDF p1 / 印刷 `2402090 (1 of 24)`；`Figure 1a; text p.1`
- 原文：`Among these, RFBs have attracted considerable attention due to several advantages (Figure 1a), such as long cycle life (>10 000 cycles, 10-20 years); inherent safety (non-flammable aqueous electrolyte); deep charge-discharge (energy is stored in the electrolyte, and there is no phase change in the solid electrodes, as opposed to conventional batteries); and decoupled capacity and power – the most remarkable feature of RFBs – which can be varied by adjusting parameters such as the volume and concentration of the electrolyte, electrode size, and stack configuration.`
- 备注：综述性概括，confidence 记为 medium；如进入旁白须写明是典型范围，不能说成单一实测值。

### E-002 — 钒氧化还原电对（verified，confidence: high）

- 主张：VRFB 正极使用 `VO₂⁺/VO²⁺` 电对（V(V)/V(IV)），负极使用 `V³⁺/V²⁺` 电对（V(III)/V(II)）；对应氧化态为 +5/+4 与 +3/+2。
- 数值 / 单位：定性
- 来源：S-002（ILPL5IPG），DOI `10.1002/adma.202402090`
- 定位：PDF p2 / 印刷 `2402090 (2 of 24)`；`text p.2; Figure 1c`
- 原文：`The redox pairs of VO₂⁺/VO²⁺ and V³⁺/V²⁺ serve as the respective redox couples in the positive and negative electrolytes of the cell.`
- 备注：定性证据。氧化态由电荷平衡确定：`VO₂⁺` 中 V 为 +5；`VO²⁺` 中 V 为 +4；`V³⁺` 为 +3；`V²⁺` 为 +2。术语映射见 `docs/00-research-review.md` 与 `docs/01-content-brief.md`。

### E-003 — 膜在 VRFB 中的作用（verified，confidence: high）

- 主张：VRFB 膜用于分隔正极液与负极液，阻止钒离子交叉混合，同时允许质子传导以在运行中维持电荷平衡。
- 数值 / 单位：定性
- 来源：S-003（RYNSZHCP），DOI `10.1007/s40820-025-01736-x`
- 定位：PDF p1 / 印刷 `Page 1 of 37 (Nano-Micro Lett. 17:260)`；`Abstract; text p.1`
- 原文：`As one of the key components in VRFBs, a membrane is employed to separate the catholyte and anolyte to prevent the vanadium ions from cross-mixing while allowing the proton conduction to maintain charge balance in the system during operation.`
- 备注：定性证据。摘要原文明确给出膜的两项功能：阻止钒交叉 + 导通质子维持电荷平衡。

### E-004 — 钒离子交叉机制与后果（verified，confidence: medium）

- 主张：钒离子穿膜由扩散、对流、迁移共同造成（以对流为主），导致电解液交叉混合、副反应、自放电、效率损失和不可逆容量损失；综述建议多孔膜孔径先降至 15 nm 以下以抑制对流，再接近钒离子尺寸以抑制迁移和扩散。
- 数值 / 单位：`15 nm`
- 条件：多孔膜孔径设计建议，综述引文 [48]；先降到 15 nm 以下抑制对流，进一步接近钒离子尺寸抑制迁移与扩散。
- 来源：S-003（RYNSZHCP），DOI `10.1007/s40820-025-01736-x`
- 定位：PDF p3 / 印刷 `Page 3 of 37 (Nano-Micro Lett. 17:260)`；`text p.3`
- 原文：`The transporting mechanism of vanadium ion crossover through the membranes includes diffusion, convection, and migration, in which convection predominates. ... All these factors arise simultaneously during the charge and discharge processes that lead to the mixing of active species on both cell sides and various side reactions could occur. Consequently, a self-discharge process will happen, resulting in efficiency losses and irreversible loss of capacity, causing the failure of the battery cell. To minimise the effects of convection on the vanadium crossover rate, the pore size should be reduced to below 15 nm, while a further reduction in pore size (close to vanadium ion sizes) is required to reduce the effect of migration and diffusion on the vanadium crossover rate [48].`
- 备注：15 nm 为综述给出的多孔膜设计建议，不是本组实验测量；引用时须保留条件。

### E-005 — Nafion 膜成本（verified，confidence: medium）

- 主张：商业 Nafion 膜价格高达 500–1000 USD/m²，显著提高 VRFB 成本并限制其广泛应用。
- 数值 / 单位：`500-1000 USD/m²`
- 条件：商业 Nafion 膜价格，综述引文 [60]；非本论文实验测量，也未给出报价日期与地区。
- 来源：S-003（RYNSZHCP），DOI `10.1007/s40820-025-01736-x`
- 定位：PDF p7 / 印刷 `Page 7 of 37 (Nano-Micro Lett. 17:260)`；`text p.7`
- 原文：`The cost of Nafion membranes, the widely used membranes for VRFB, is as high as 500–1000 USD per m² [60], which considerably increases the cost of VRFBs, limiting the broad application of VRFB systems.`
- 备注：价格引自综述二次来源 [60]；旁白可表述为“综述给出的 Nafion 膜价格约 500–1000 美元每平方米”，不得说成本研究实测。

### E-006 — 膜的导电性—选择性权衡（verified，confidence: high）

- 主张：膜的导电性与渗透性相互关联：提高离子电导的改性常伴随钒离子渗透增加，降低钒离子交叉往往又降低质子电导，因此难以同时优化。
- 数值 / 单位：定性
- 来源：S-003（RYNSZHCP），DOI `10.1007/s40820-025-01736-x`
- 定位：PDF p7 / 印刷 `Page 7 of 37 (Nano-Micro Lett. 17:260)`；`text p.7`
- 原文：`The difficulty in enhancing the selectivity of an IEM stems from the fact that conductivity and permeability are somewhat correlated since both parameters depend on the movement of ions through the membrane. Modifications of IEMs aimed to improving their conductivity are often accompanied with increased vanadium ion permeation. Conversely, lowering the active ions crossover invariably leads to a decrease in proton conductivity.`
- 备注：定性机制证据，是方向 A“膜的两难”的核心问题陈述。

### E-007 — NPBI 的定义与膜结构制备（verified，confidence: high）

- 主张：NPBI 是论文明确给出的 rigid naphthalene-containing polybenzimidazole 缩写；作者通过调节 NIPS 中的溶剂/非溶剂交换制备出具有蛋形孔和致密孔壁的多孔膜。
- 数值 / 单位：定性
- 来源：S-001（DTLRX6L2），DOI `10.1007/s12209-025-00435-3`
- 定位：PDF p1 / 印刷 `320`；`Abstract; text p.320`
- 原文：`Here, we used rigid naphthalene-containing polybenzimidazole (NPBI) to prepare a porous membrane with unique egg-shaped pores by adjusting solvent/non-solvent exchange in NIPS. The dense pores with a size of 3.6 Å arranged dispersedly between egg-shaped pores.`
- 备注：NPBI 在论文摘要首次出现即给出全称；PDF p2 再次使用同一全称；制备为常规 NIPS（非溶剂 water、IPA、n-heptane/HEP）；合成细节在 Fig. S1 / SI，不在主文。不可把 NPBI 当作通用聚苯并咪唑缩写。

### E-008 — 3.6 Å 致密孔与钒离子尺寸（verified，confidence: high）

- 主张：NPBI@HEP 的 3.6 Å 孔由 WAXS 散射峰推算，位于蛋形大孔之间的致密结构中，小于水合钒离子（>8.1 Å）。
- 数值 / 单位：`3.6 Å`
- 条件：NPBI@HEP 膜；WAXS 散射矢量 Q ≈ 1.74 Å⁻¹ 对应孔尺寸约 3.6 Å（Fig. 4b）；水合钒离子尺寸引文 [26, 33]，论文表述为 >8.1 Å。
- 来源：S-001（DTLRX6L2），DOI `10.1007/s12209-025-00435-3`
- 定位：PDF p5 / 印刷 `324`；`Fig. 4b; text p.324`
- 原文：`As shown in Fig. 4b, NPBI@HEP shows a distinct peak at a scattering vector (Q) of ~1.74 Å⁻¹, corresponding to a pore size of ~3.6 Å. This 3.6 Å pore size is attributed to the pores within the dense structure between the egg-like pores of NPBI@HEP, which is smaller than hydrated vanadium ions (> 8.1 Å) [26, 33].`
- 备注：3.6 Å 是 WAXS 推算的致密区孔尺寸，不是“孔壁厚度”；旁白应采用孔尺寸表述。

### E-009 — NPBI@HEP 的 VO²⁺ 渗透率（verified，confidence: high）

- 主张：1.4 µm 厚的 NPBI@HEP 的 VO²⁺ 渗透率为 2.28×10⁻⁷ cm²/h，显著低于 Nafion 212 的 6.01×10⁻⁵ cm²/h，表明更高选择性。
- 数值 / 单位：`2.28e-7 cm²/h`
- 条件：常规渗透池（conventional permeation cell）测试，NPBI@HEP（1.4 µm）与 Nafion 212 对照（Fig. 4a）；测试对象为 VO²⁺。
- 来源：S-001（DTLRX6L2），DOI `10.1007/s12209-025-00435-3`
- 定位：PDF p5 / 印刷 `324`；`Fig. 4a; text p.324`
- 原文：`However, even though it is only 1.4 μm in thickness, the VO²⁺ permeability of NPBI@HEP decreases to as low as 2.28 × 10⁻⁷ cm²/h, which is significantly lower than that of Nafion 212 (6.01 × 10⁻⁵ cm²/h), indicating much higher selectivity.`
- 备注：2.28×10⁻⁷ cm²/h 是 VO²⁺ 的渗透率（permeability, P），不是电导率；数值越低表示对钒离子的阻挡性越好。

### E-010 — 水合质子尺寸与超薄厚度对质子传导的补偿（verified，confidence: medium）

- 主张：3.6 Å 孔也小于水合质子（4.12 Å）；作者指出 NPBI@HEP 的超低厚度（1.4 µm）可弥补这一不利影响，实现快速质子传输。
- 数值 / 单位：`4.12 Å`
- 条件：水合质子尺寸引文值 4.12 Å；NPBI@HEP 膜厚 1.4 µm。该机制为作者对面积电阻结果的解释，不是对膜内传输路径的直接观测。
- 来源：S-001（DTLRX6L2），DOI `10.1007/s12209-025-00435-3`
- 定位：PDF p5 / 印刷 `324`；`text p.324`
- 原文：`Most importantly, even though the 3.6-Å pores are smaller than hydrated protons (4.12 Å), the ultralow thickness of NPBI@HEP can remedy this negative effect on proton transport. Fast proton transport can also be realized across the 1.4-μm-thick NPBI@HEP.`
- 备注：作者解释；同页还提到 NPBI 膜亲水性高、吸水率高于 Nafion 212（13.62%）。旁白必须保留“孔小 + 膜薄”双条件，不能把作者解释说成直接观测机制。

### E-011 — NPBI@HEP 面积电阻与 Nafion 212 对比（verified，confidence: high）

- 主张：NPBI@HEP 的面积电阻（AR）为 0.015 Ω·cm²，低于 Nafion 212 的 0.08 Ω·cm²，约低 5 倍；论文称其为已报道 VFB 膜中最低 AR。
- 数值 / 单位：`0.015 Ω·cm²`
- 条件：NPBI@HEP 与 Nafion 212 的面积电阻测量（Fig. 5b–e）；结论段给出约低 5 倍；主文未详列测试温度、电解液与设备参数，详细值见 Table S1（SI）。
- 来源：S-001（DTLRX6L2），DOI `10.1007/s12209-025-00435-3`
- 定位：PDF p5 / 印刷 `324 (also p.325-326)`；`Fig. 5b–f; text p.324-326`
- 原文：`Similarly, the thinnest NPBI@HEP displays a low AR of 0.015 Ω cm², although it has the very dense pore walls between egg-shaped pores. (p.324) ... Worth noting is that the AR of NPBI@HEP is much lower than that of Nafion 212 (0.08 Ω cm²) with excellent ion conductivity, which is also the lowest value ever reported for VFBs (Fig. 5f). (p.325)`
- 备注：0.015 Ω·cm² 是面积电阻，不是电导率；0.08 Ω·cm² 见 PDF p6（印刷 p325）；“约低 5 倍”见 PDF p7 结论（印刷 p326）。

### E-012 — NPBI@HEP 单电池性能（verified，confidence: high）

- 主张：使用 NPBI@HEP 的钒液流单电池在 200 mA/cm² 下库仑效率 98.57%、能量效率 81.72%，并在 200 mA/cm² 下稳定循环 500 圈；在 80–200 mA/cm² 区间 CE、VE、EE 均高于 Nafion 212。
- 数值 / 单位：`98.57 (CE); 81.72 (EE); 500`；`% (CE); % (EE); cycles`
- 条件：VFB 单电池，NPBI@HEP（1.4 µm）与 Nafion 212 对照；测试电流密度 80–200 mA/cm²；200 mA/cm² 下测得 CE 98.57%、EE 81.72% 并稳定循环 500 圈（Fig. 7a,b；摘要）。
- 来源：S-001（DTLRX6L2），DOI `10.1007/s12209-025-00435-3`
- 定位：PDF p1（摘要，CE 98.57%、EE 81.72%）与 PDF p7（Fig. 7a,b，EE、500 圈） / 印刷 `320 (also p.326)`；`Abstract; Fig. 7a,b (p.326)`
- 原文：`Demonstrated in a vanadium flow battery, its coulombic efficiency was 98.57% and energy efficiency reached 81.72% at 200 mA/cm². (Abstract p.320) ... In particular, the VFB assembled with NPBI@HEP achieves an exceptionally high EE of 81.72% at a high current density of 200 mA/cm². Moreover, the assembled VFB can also maintain stable performance during 500 cycles at 200 mA/cm², indicating high stability and reliability (Fig. 7b). (p.326)`
- 备注：所有性能数字均绑定条件：NPBI@HEP 单电池、200 mA/cm²；不得写成普适性能或电堆/量产性能。

### E-013 — 水合钒/载流离子尺寸简化口径（rejected，confidence: low）

- 主张：综述将钒离子半径概括为 >0.6 nm、载流离子半径概括为 <0.3 nm，并据此描述多孔膜的离子筛分机制。
- 状态：**rejected（否决记录，不进入内容基线与旁白）**
- 来源：S-003（RYNSZHCP），DOI `10.1007/s40820-025-01736-x`
- 定位：PDF p3 / 印刷 `Page 3 of 37 (Nano-Micro Lett. 17:260)`；`text p.3; Fig. 1d`
- 原文：`…the radius of vanadium ions (VO₂⁺, VO²⁺, V³⁺/V²⁺) is greater than 0.6 nm [43], while the radius of charge carriers (H⁺, H₃O⁺, SO₄²⁻, and HSO₄⁻) is less than 0.3 nm [44]. The difference in pore sizes enables the development of porous membranes by the ion-sieving mechanism (Fig. 1d).`
- 否决原因：该简化口径与方向 A 一手论文 DTLRX6L2 的尺寸数据口径不一致：DTLRX6L2 报告 3.6 Å 孔小于水合钒离子（>8.1 Å）且也小于水合质子（4.12 Å），并非“孔小于钒、大于质子”的二值筛分；该综述同时把半径/直径口径与多类载流离子混在一起且未给出一手测量细节，容易夸大钒离子与质子尺寸差。故标记 rejected，旁白改用 E-008 与 E-010 的原始表述。

## 3. 统计汇总

| 状态 | 数量 | 说明 |
|---|---:|---|
| total | 13 | data/evidence.json 总记录数 |
| verified | 12 | 可进入内容基线 |
| pending | 0 | 无待核实记录 |
| rejected | 1 | E-013，保留否决原因，不进入旁白 |
| usable_for_content | 12 | 全部 verified 且均在内容基线中引用 |
