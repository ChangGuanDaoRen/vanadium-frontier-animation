# 课堂一页讲义 · 全钒液流电池的膜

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
