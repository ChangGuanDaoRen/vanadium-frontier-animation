# M1 验收记录

- 日期：2026-12-23
- 阶段：M1 — 科研证据库建设与内容基线
- 状态：**PASS**
- 执行命令：`python tools/check_evidence.py`（项目根目录）
- 证据源：`data/sources.json`、`data/evidence.json`
- 内容基线：`docs/01-content-brief.md`

## 1. 实际运行输出

以下为 2026-12-23 实际运行输出（exit 0），不是报告示例：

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

## 2. 最新统计

| 项 | 数量 |
|---|---:|
| 来源 `sources` | 4 |
| 全文可核来源 | 3（S-001、S-002、S-003） |
| Evidence 总数 | 13 |
| `verified_total` | 12 |
| `pending_total` | 0 |
| `rejected_total` | 1（E-013） |
| `claim_referenced_verified` | 12 |
| `usable_for_content` | 12 |
| `unused_verified` | 0 |

说明：`usable_for_content` 是按内容基线 `docs/01-content-brief.md` 的 C1–C8 实际引用的 unique verified Evidence 计算，不再直接取整个 verified 数组长度。

## 3. E-013 最终处理

`E-013` 保留为 `rejected`，但否决对象已限定为**推论**，不是综述原文：

- 来源陈述真实性：`true`。`RYNSZHCP` PDF p3 确实写出“钒离子半径 >0.6 nm、载流离子半径 <0.3 nm”的综述表述，已在 Zotero PDF 中逐句核对。
- 原始数值独立核验：`false`。该综述引用 [43] Yang et al., J. Membr. Sci. 450, 12–17 (2014), DOI `10.1016/j.memsci.2013.08.048`；[44] Liu et al., ChemElectroChem 4, 2184–2189 (2017), DOI `10.1002/celc.201700244`；两篇均不在当前 Zotero 库，无法通过 Zotero 读取原文。
- `rejected_object`：`inference_not_statement`。
- 被否决的推论：把该一般性尺寸对比直接用于解释 `NPBI@HEP` 的特定孔道传输机制。
- 不否决：综述原文的存在与字面陈述。
- `usage_scope`：`not_applicable_to_npbi_specific_mechanism`；不进入内容基线与旁白。

## 4. E-011 / E-012 跨页定位修正

### E-011（面积电阻）

已增加 3 个 `source_locations`：

- PDF p5 / 印刷 p324 / `Fig. 5b–e; text p.324`：`0.015 Ω cm²`。
- PDF p6 / 印刷 p325 / `Fig. 5f; text p.325`：`Nafion 212 (0.08 Ω cm²)`。
- PDF p7 / 印刷 p326 / `Conclusion`：`approximately five times lower than that of Nafion 212`。

### E-012（单电池性能）

已增加 2 个 `source_locations`：

- PDF p1 / 印刷 p320 / `Abstract`：`CE 98.57%`、`EE 81.72% at 200 mA/cm²`。
- PDF p7 / 印刷 p326 / `Fig. 7a,b; text p.326`：`EE 81.72% at 200 mA/cm²`、`500 cycles at 200 mA/cm²`。

不再用单个 PDF 页码掩盖跨页引用。

## 5. 证据层级修正

| Evidence | 字段/分段 | 结论 |
|---|---|---|
| E-008 | `E-008a` `direct_measurement`；`E-008b` `cited_literature_value` | 3.6 Å 是 WAXS 直接推算；水合钒 >8.1 Å 是转引值，`independent_source_verified=false` |
| E-010 | `E-010a` `cited_literature_value`；`E-010b` / `E-010c` `author_interpretation` | 水合质子 4.12 Å 是转引值；超薄厚度补偿与亲水性促进质子传输都是作者解释，不是直接观测 |
| E-009 / E-011 / E-012 | `direct_measurement` | 渗透率、面积电阻、单电池性能为论文实验/测试结果 |
| E-007 | `paper_statement` | NPBI 定义与 NIPS 制备为论文自身陈述 |
| E-001 / E-002 / E-003 / E-004 / E-005 / E-006 | `review_synthesis` | 综述概括；两篇综述共享通讯作者，不构成独立验证 |

## 6. 随机抽查

抽查规则：固定随机种子 `20261223`，从 12 条 verified 中抽取 `ceil(12×10%)=2` 条。

抽查结果：

| Evidence | 抽查页面 | 核对内容 | 结果 |
|---|---|---|---|
| E-011 | Zotero `DTLRX6L2` PDF p5–p6（另核 p7 结论） | 0.015 Ω·cm²（p5）；Nafion 212 0.08 Ω·cm²（p6）；约低 5 倍（p7） | 一致 |
| E-009 | Zotero `DTLRX6L2` PDF p5 | 2.28×10⁻⁷ cm²/h；Nafion 212 6.01×10⁻⁵ cm²/h；1.4 µm；VO²⁺ | 一致 |

补充核验：E-012 的 PDF p1 摘要与 p7 Fig. 7 也已重新读取，CE 98.57%、EE 81.72%、500 圈与 200 mA/cm² 条件一致。

原文一致率：2/2 = **100%**；页码准确；数字与单位准确；实验条件保留；证据层级未混淆。

## 7. 剩余限制

1. `E-013` 的原始引文 [43]/[44] 不在 Zotero 库，数值未独立核验；已按综述报告值记录，并禁止用于 NPBI 特定机制。
2. `E-008b`（水合钒 >8.1 Å）与 `E-010a`（水合质子 4.12 Å）是 `DTLRX6L2` 转引值，原始文献 [26,33] 未在 Zotero 库独立核验。
3. `DTLRX6L2` 的拉伸强度与面积电阻详细测试条件主文未列全，论文指向 SI（Table S1 等）；本阶段未读取 SI，未补写条件。
4. `S-004`（KS3Y256J）无主文 PDF，仅登记为文献缺口，不用于方向 A。
5. 本验收不涉及 TTS、音频、动画或渲染；这些属于后续阶段。
