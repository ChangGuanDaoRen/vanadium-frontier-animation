# 分阶段实施路线图（Implementation Roadmap）

- 日期：2026-12-24
- 性质：待用户批准后按阶段执行；本阶段（研究）不执行以下任何步骤。
- 配套：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\local-deployment-plan.md`（详细命令/预算/风险）、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`（验收题）、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\*.md`（设计与协议）。

---

## 1. 里程碑总览

| 阶段 | 名称 | 预计工作量 | 依赖 | 是否需要用户批准 | 出口（Exit） |
|---|---|---|---|---|---|
| **P0** | 工作区与依赖准备 | 0.5 天 | 本方案通过；批准创建目录+局部 npm | ✅（批准 1、2） | `animation-lab` 可截图并首次提交；边界检查通过 |
| **P1** | 视觉 QA 工具包 + 评审协议 + 植入缺陷集 | 2–3 天 | P0 | 否（仅本地脚本） | 工具在 `vanadium` 只读验证通过；机器检查 0 误报；植入缺陷可测 |
| **P2** | 知识库 v1 + Skills v1 + 隔离 Reviewer 试点 + 7 题 brief 定稿 + 2 题试点 | 3–5 天 | P0、P1；批准 3（子 Agent）、4（模型额度）、5（技能资产） | ✅ | Reviewer 召回≥8/10；`kb_check` PASS；2 题全工件完成 |
| **P3** | 7 题完整基准：基线轮 + 干预轮 + 反重复 + 人工抽查 | 1–2 周 | P2；用户确认额度/Reviewer 模型 | ✅（启动前确认额度） | 分数表/反重复/QA/人工签字齐全；门禁判定 |
| **P4** | 持续进化（正式项目/定期维护/可选引擎） | 持续 | P3 门禁通过（或进入并按轮次） | 每个范围扩张前 | 每轮有评分对比；规则过期复审；案例补齐 |

```text
P0 ─► P1 ─► P2 ─► P3 ─┬─► 门禁通过 ─► P4（正式项目解冻 + 持续进化）
  ▲          ▲          └─► 未通过 ──► 按失败项回 P1/P2/P3 子集复跑
  └─ 用户批准
```

---

## 2. 各阶段任务分解

### P0 — 工作区与依赖（0.5 天）

| 项 | 内容 |
|---|---|
| 输入 | 本套研究文档；用户批准；`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\local-environment-inventory.md` 的工具清单 |
| 步骤 | 1. 在 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\` 建目录树（见 deployment §3）+ `git init`；2. `npm init -y` + `npm i -D playwright-core@1.66.1`；3. 写 README/AGENTS/.gitignore；4. 复制研究文档到 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\research\`；5. 用 Chrome 截一张 1080p 测试图验证链路；6. 写 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\dependencies.md` |
| 输出 | 工作区空壳、依赖清单、验证截图、首个提交 |
| 验收命令 | `git status` 干净；截图存在且 1920×1080；`git -C C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation status --short` 仍只有 `?? PROMPT-for-gpt.txt` |
| 失败处理 | npm 网络/安装失败 → 重试；改用临时复制 `vanadium` 的 `node_modules\playwright-core` 并记录；不轻易改全局配置 |
| 回滚 | 删除新工作区目录（无系统改动） |
| 硬件/API | 无模型调用；磁盘 ≈30 MB |

### P1 — 视觉 QA 工具包（2–3 天）

| 项 | 内容 |
|---|---|
| 输入 | P0；`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\visual-quality-assurance.md`；`vanadium` 的 `layout-check.mjs`/发布探针思想（只读参考） |
| 步骤 | 顺序实现并自测：① `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\capture_frames.mjs`（加载 HTML?render → draw(frame) → 关键帧/序列/2 fps 联系表原图）；② `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\contact_sheet.py`；③ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\layout_check.mjs`；④ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\frame_metrics.py`（覆盖/重心/对称/色数/差分/入场代理）；⑤ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\text_ocr.py`；⑥ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\video_probe.py`（含 BT.709 四标签/AAC/faststart/帧数）；⑦ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\generate_review_packet.py`；⑧ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\templates\review-*.md`；⑨ `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\qa-seeded\` 10 项植入缺陷（脚本或静态帧）；⑩ `reports\p1-smoke\` 记录：在 `vanadium` 全片只读跑一遍（不写回项目） |
| 输出 | 9 个工具/模板 + 植入缺陷集 + 自测报告 + `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\operations.md` |
| 验收 | ① `vanadium` 全片跑 A1/A2/A6/A8/A9/A10 全通过（既有合法片不误报）；② 植入缺陷中的文字/闪烁/出格/时间错位等机器可直接抓到的项全抓；③ 一份基线联系表+指标 JSON 生成 ≤60 s（不含渲染）；④ 所有输出写到 `temp\`/`reports\`，没有任何对正式项目的写操作 |
| 失败处理 | 指标阈值误报 → 调阈值并在报告记原因；某工具不稳定 → 降级为辅助并在 knowledge pending 记录 |
| 回滚 | git revert / 删除工具文件 |
| 硬件/API | 0 模型调用；CPU 分钟级；磁盘 <150 MB |

### P2 — 知识/技能/Reviewer/基准定稿 + 2 题试点（3–5 天）

| 项 | 内容 |
|---|---|
| 输入 | P0–P1；用户批准子 Agent 扩展/模型额度/技能资产更新 |
| 步骤 | A. 知识：建 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\INDEX.md` 与 10 域约 25–35 条种子（来自 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-knowledge-map.md`；每条来源/日期/level；禁止编造），写 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\kb_check.py` 并跑通。B. 技能：在 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\skills\` 写草稿 4 新+1 升级（`animation-director`/`visual-design`/`storyboard-animatic`/`visual-reviewer` + `animation-principles` 增强），经用户批准后入 `C:\tools\agent-skills` 并同步 `~/.pi/agent/skills`（走既有 agent-config 流程；改后 `/reload`）。C. Reviewer：复制 Pi 示例 subagent 扩展 + 写 `~/.pi/agent/agents\visual-reviewer.md`（只读/输出格式/证据要求）；用植入缺陷 + `vanadium` 联系表校准；未过则修 prompt 或换网关中另一视觉模型。D. 基准：写 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\tasks\T1..T7\brief.md` 与 fixtures（T5 CSV 等；T7 主题与事实/边界确认）；写汇总脚本。E. 试点：跑 T1 或 T7（叙事）+ T4 或 T6（技术）两题全流程（含 2 方向配方、分镜、animatic、成片、自审、独立评审、修复），记录时间/调用量。F. 写 `reports\p2-pilot-report.md`（发现的流程漏洞与改动） |
| 输出 | knowledge v1、skills 草稿+资产仓库提交、Reviewer 配置、7 题 brief、2 题 run 工件、试点报告 |
| 验收 | ① `kb_check` 0 错；active 条目均有来源；② Reviewer 植入缺陷召回 ≥8/10、输出模板完整、抽 10 条问题全部带证据；③ 两个试点题完成 8 类工件、能看出与旧范式（中轴信息图+淡入）在至少 2 个维度不同；④ 未通过项有书面改进单而非隐藏 |
| 失败处理 | 试点失败 → 列失败类→回 P1/P2 修（不降标准）；subagent 不可用 → Reviewer 改人工新会话执行，流程照跑 |
| 回滚 | 删除扩展/agent 文件 + `/reload`；技能资产 revert；工作区 git；无强制改动 |
| 硬件/API | 模型调用（试点 2 题，约定预算）；磁盘 <700 MB；单任务渲染 |

### P3 — 7 题基准对照（1–2 周）

| 项 | 内容 |
|---|---|
| 输入 | P2 全部通过；用户确认运行额度与 Reviewer 模型；基线定义（现有 3 技能+无新工具/知识） |
| 步骤 | 1. **基线轮**：同模型/同工具环境，按 `benchmark` 文档跑 7 题（禁用 Skills v1/knowledge/新工具；记录环境 hash）；2. **干预轮**：启用 v1 技能/知识/QA 工具跑 7 题；3. 每轮跑 A14 指纹与 R1–R9；4. 两轮都跑 QA 植入缺陷校准；5. 人工抽查（首轮两轮均全 7 题看联系表；全片至少 2 题/轮）；6. `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\score_rollup.py` 生成分数表（每维度/题/轮、平均、min、Δ、问题类别分布、自评偏差）；7. 写 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\scores\gate-report.md`：达标否、解冻建议/失败项清单；8. 若达标，酌情在 P3 尾部做 optional pilot（Motion Canvas 单题、three.js 小样、Blender 3 静帧），结果单独报告，不混入主分数 |
| 输出 | 两轮 14 个 run 工件 + `scores\*.json` + `gate-report.md` + 人工抽查记录 |
| 验收 | ① 14 个 run 齐全（缺件=该题 0 分）；② 分数表可追溯到每份评审原文与指标；③ 达标判据严格按 benchmark（avg≥80、min≥65、R1–R9 全过、QA≥8/10、人工认可）；④ 若未达标，产出可操作的修复清单（哪条技能/工具/规则） |
| 失败处理 | 预算超 → 降 Reviewer 双评为单评、先跑 4 题关键子集并注明“未全量”；时间超 → 分批，不压缩验收；基线过高 → 加难并升 benchmark_version（记录） |
| 回滚 | 不达标即继续冻结正式项目；工件保留；任何试验工具目录删除 |
| 硬件/API | 最大：每轮 7 题；单题渲染 ≤5 分钟（分批）；需用户确认模型额度；temp 清理脚本 |

### P4 — 持续进化（门禁后）

| 项 | 内容 |
|---|---|
| 触发 | P3 门禁通过 + 用户批准进入正式项目/继续维护 |
| 常规循环 | ① 新项目（`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<name>`）按 Stage 1–9 与 G1–G4 门禁执行；② 每次评审→候选 lessons；③ 每 1–2 周维护会话：审 pending → 晋级/淘汰/改技能；同步资产仓库与 `/reload`；重跑受影响基准子集；④ 记录 benchmark_version/模型版本的对照表 |
| 触发式升级 | 按 deployment §5.2 的触发表逐项评估（three.js、Motion Canvas、D3/Vega、Manim、Blender 静帧、图像参考）；每次只变一个因素，实验结论入 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\experiments\`；不显著优于现有就归档并卸载 |
| 验收 | 每轮都有：知识变更记录、分数/问题类对比、过期规则清理记录；正式项目交付按 G1–G4；无“只有文档无验证”的变更 |
| 估计 | 维护 0.5–1 h/周 + 项目期正常工作；基准全量仅在模型大版本升级或重大技能改造后重跑 |

---

## 3. 依赖关系与关键路径

- 关键路径：`用户批准 → P0 → P1 → P2（知识/技能/Reviewer/题）→ P3（基线+干预）→ 门禁 → P4`。
- 可并行的小项（不改变顺序依赖）：知识库条目写作（P2）可在 P1 末由 Agent 先起草（仅写工作区 `pending`）；7 题 brief 可在 P1 间起草（P2 定稿）。
- **不可跳过**：P1 工具先行（否则 P2 试点没法“看见”）；P2 植入缺陷校准（否则 P3 评审不可信）；P3 基线轮（否则无法证明提升）。
- 阻塞条件：用户未批准子 Agent 扩展 → 用人工新会话 Reviewer 替代，只影响效率不影响流程；网关额度未确认 → 暂停 P2 试点与 P3，不擅用。

---

## 4. 每阶段回滚与保留

| 阶段 | 改动位置 | 回滚方式 | 保留物 |
|---|---|---|---|
| P0 | 新目录 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`；工作区 `node_modules` | 删除目录 | 研究文档（`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\` 不变） |
| P1 | 工作区 tools/templates/benchmarks/qa-seeded | git revert/删除 | 只读参考的 `vanadium` 不变 |
| P2 | `~/.pi/agent/extensions/subagent`、`~/.pi/agent/agents\visual-reviewer.md`、`C:\tools\agent-skills`、`~/.pi/agent/skills`、`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\`、`skills\`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\tasks` | 删扩展 + `/reload`；资产仓库 revert + 同步还原；工作区 git | 调研文档、已有 `animation-principles` 原版备份（资产仓库历史） |
| P3 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\runs\`、`scores\`、`reports\`、`temp\` | 保留分数与评审；删 temp/runs 大文件 | `scores\*.json` 与 gate-report（永久） |
| P4 | 同项目目录/资产仓库/知识库 | 按项目 git/资产仓库 revert | 所有历史评分与规则状态 |

**任何阶段都不得**：修改 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation` 的文件；重写 `C:\my\memory` 文件（只经 `memory_*`）；购买/启用付费服务；把凭据写入文件。

---

## 5. 立即可以开始（拿到批准后第一小时）

1. 批准清单（`local-deployment-plan.md` §7）一次性答复；不需要用户再逐项决策。
2. 执行 P0：建目录、`git init`、局部装 `playwright-core@1.66.1`、截第一张测试图、复制研究文档、首提交。
3. 下一步进入 P1 的 `capture_frames.mjs` + `contact_sheet.py`（用它给 `vanadium` 生成一张只读基线 contact sheet，作为工具验收）。

**未获批准前**：不再执行任何安装、写 `~/.pi`、改技能源或调用批量模型；本阶段到此停住，等待用户审阅 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\animation-intelligence-executive-summary.md` 与研究文档。
