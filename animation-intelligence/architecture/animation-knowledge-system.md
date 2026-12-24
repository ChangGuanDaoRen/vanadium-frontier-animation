# 动画知识库与经验系统设计

- 日期：2026-12-24
- 配套：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-knowledge-map.md`（知识内容地图与条目规范）；`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-agent-architecture.md`（角色与目录）。

---

## 1. 为什么要分层：五类知识各归其位

| 层 | 放什么 | 物理位置 | 写入方式 | 加载时机 | 寿命 |
|---|---|---|---|---|---|
| **Skills（怎么做工作）** | 路由、阶段流程、检查表、强制 gate、参考路径 | `C:\tools\agent-skills\skills\<name>\SKILL.md`（同步到 `~/.pi/agent/skills`） | 经资产仓库评审/提交；改动后 `/reload` | 启动只广告 description；命中任务读全文 | 长（流程/判断），但随模型升级复审 |
| **Knowledge（知道什么）** | 视觉设计、运动原则、镜头、技术、科学可视化、rubric、案例、反模式 | 建库后 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\` | 只能经 `knowledge` 提交流程（脚本校验 front matter） | 技能按 `INDEX.md` 路由，按需读 2–4 条 | 长；有 `status/verified` |
| **References（外部案例）** | 优秀作品拆解、官方文档、论文、工程文章 | `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\references\`（+ 来源 URL/日期） | 人工/调研 Agent 写；禁止无来源 | 按任务读 | 长；需定期链接复查 |
| **Project record（本项目）** | brief、directions、style-spec、storyboard、motion-spec、评审报告、渲染记录 | `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<proj>\` 或基准 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\runs\...` | 项目内 Agent 直接写（阶段工件） | 本项目全程 | 项目寿命；归档不删 |
| **Memory（用户/跨项目偏好）** | 经多次验证的稳定偏好、长期决定、红线 | `C:\my\memory`（只经 `memory_*` 工具） | `memory_add`（五件套：title/body/type/source/why） | 每任务按需 `memory_context` | 长期；被新证据用 `supersede` 不删 |

**边界铁律**
- 项目事实（镜头数、读数、评审意见）**不得**写进 Knowledge 或 Memory（除非经慢循环抽象成可迁移规则）。
- Knowledge 里不复制 Skills 的流程；Skills 里不复制 Knowledge 的正文（只给路径+触发条件）。
- 一次性的截图/读数/日志不写入任何长期层（只在项目 `reports\`）。
- 凭据、私密信息禁止进入任何一层；这本身是用户红线（长期记忆库已有禁止条目，写入前先 `memory_recall` 查重）。

---

## 2. 知识条目的生命周期（写入—验证—晋级—退役）

```text
现象/评审问题/基准失败
        │  ①候选（pending）
        ▼
knowledge/pending\YYYYMMDD-<slug>.md
        │  （必须含：来源/触发帧号或任务/问题描述/建议规则/适用边界/证据等级）
        ├─ 只在单任务出现 → 留在 pending（不进技能强制）
        │
        │  ②在第二个独立任务/基准中再次命中（或官方来源确证）
        ▼
knowledge\<domain>\<id>.md  （status: active，提升 INDEX）
        │
        │  ③基准回归：写入后同一类错误不再出现；未伤害其他维度
        ├─ 未改善/有害 → status: deprecated（保留文件与历史，不删）
        ▼
        │  ④模型升级/技术栈变化后重跑基准：规则若不再需要 → deprecated
        └─ 长期跨项目稳定的用户偏好 → memory_add（经用户明确认可）
```

规则（来自本机教训与 LangChain design-agent 的 Bitter Lesson）：
1. **两次验证**：单次失败先写 pending；同类问题出现 ≥2 次才升级为强制规则。避免把偶发问题写成永久教条。
2. **区分“模型缺陷补偿”与“设计品味”**：补偿弱模型硬编码规则会随模型升级过期；真正的品味（一帧一个焦点；安全区/对比度；示意必须标注；不伪造数据）才长期保留。每条 active 规则须标 `expires_on_model_change: true|false`。
3. **可度量优先**：能写成确定性检查的（碰撞、对比度、帧数、色彩标签、反重复指纹）直接进工具（gate），不靠文字提醒。
4. **deprecated 不删除**：Markdown 文件保留，INDEX 标 deprecated，便于复盘。

---

## 3. 检索与加载策略（控制上下文）

- 启动加载：只有技能 description。
- 阶段开始：技能主文件 → `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\INDEX.md`（一屏：主题/文件/状态/一句话）→ 只读该任务所需 2–4 条。
- 案例：读 1–2 个最接近的（新任务先检索 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\references\cases\INDEX.md` 的题材/技术/风格标签）。
- 禁止：把 30–50 个案例或整本知识库贴进对话；禁止每次写全文回灌；禁止重复加载同一长文件超过 1 次（需要时写摘要文件）。
- 每份知识/技能 front matter 含 `applies_to`、`not_for`、`source`、`evidence_level`、`last_verified`，便于精准过滤。

---

## 4. 与基准测试的闭环（知识系统如何“证明自己有用”）

| 机制 | 做法 | 证据 |
|---|---|---|
| 前置基线 | P3 首轮：只用现有 3 个技能 + 现有工具跑 7 项基准，记录分数/问题标签/观看帧数 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\scores\baseline.json` |
| 干预轮 | 加入 v1 Skills + tools + knowledge 后同题同模型重跑（记录模型版本/随机性） | 对比表按维度与问题类别 |
| 规则级归因 | 评审问题标签按规则 id 记账：某规则新增后，其目标问题类频次是否下降；非目标类是否回归 | 每轮 score 增量与 issue 计数 |
| 反重复 | 跨任务视觉指纹（见 benchmark 文档）证明多样性提升 | 冲突率/模板率指标 |
| Reviewer 校准 | 用“植入缺陷”基准验证自动+VLM 审查的召回率；未命中则修 rubric/工具，不伪称通过 | 命中率表 |

**没有上述证据就不算“能力提升”**；安装工具、写 Skill 数量、Agent 自评“优秀”均不算完成。

---

## 5. 初始种子内容（P1–P2 交付建议）

| 域 | 首批条目（每条一文件） |
|---|---|
| visual-design | 视觉层级三比法；安全区与后排可读；语义色表；低覆盖率的病因；构图重心偏移；纸面/深色反套路 |
| motion-principles | 缓动选择表；时长与距离；stagger 与 1/3 规则； anticipation/follow-through/arc 配方；弹簧参数；帧确定性与 pure function |
| cinematography | 镜头运动清单与幅度阈值（何时可感知）；景别变化；宏观↔微观连续镜头；转场类型与语义 |
| technical | Canvas 2D 原语与变换；SVG 协同；2.5D 视差；确定性伪随机；帧渲染→FFmpeg 色彩四标签；探针/联系表；内存预算 |
| scientific-viz | 示意 vs 实测标注；比例尺与单位；离子/价态色；膜/孔/通道示意；把“作者解释”与“观测”分开；单电池不外推 |
| review-rubrics | 100 分 rubric 细化锚点（与 benchmark 共用）；问题类别与严重度；VLM 审片 prompt；植入缺陷清单 |
| anti-patterns | 13 镜同一版式的教训（来本轮审计）；“光晕=运动”；“粒子海”；暗底霓虹；所有元素同时淡入；伪 3D 阴影堆砌 |
| case-studies | 首批 10–15 个（官方来源可开源/可访问）：科普/科学可视化/工业/数据/电影化 2D 分类型；每个含可迁移与不可照搬 |
| lessons | `pending` 从 P2 开始积累，不预设编造 |

> 案例来源纪律：只记录**实际打开并核实**的官方页面/视频链接与访问日期；不得写没验证过的标题/作者/链接；版权上只记录观察与可迁移方法，不复制原片素材。

---

## 6. 维护角色与节奏

| 谁 | 动作 | 频率 |
|---|---|---|
| 主 Agent | 每次评审后往项目 `lessons-candidates.md` 写 1–5 条（带证据）；不直接改 knowledge | 每阶段 |
| 评审/基准脚本 | 汇总问题类别、命中的知识 id、视觉指纹；检查知识引用是否与产出对应 | 每个任务/每轮基准 |
| 维护会话（人工发起） | 审 pending → 晋级/合并/标 deprecated；更新 `INDEX.md`；同步 Skills 引用；重跑基准验证 | 每 1–2 周或每完成 1 轮基准 |
| 用户 | 批准涉及成本/配置变更的步骤；人工终验；确认哪些偏好进长期记忆 | 按阶段 |

**健康度指标（每轮基准报告给出）**：active 规则数、deprecated 数、pending 数（>10 需清理）、知识条目引用命中率（被技能实际引用/未引用即僵尸）、每任务平均上下文加载知识 token、重复问题复发率。

---

## 7. 工具与自动化（P1 计划，暂不实施）

- `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\kb_check.py`：校验 front matter、必填字段、INDEX 一致性、链接/路径存在、`status` 合法性、重复 id。
- `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\kb_query.py`（或只让 Agent 读 INDEX）：按 domain/tag 列出条目（不做向量库；文件小、加载点明确）。
- `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\lesson_propose.py`：从 review JSON 提取候选 lessons，append 到 pending。
- 不采用向量数据库/embedding 检索：本机无本地 embedding 模型且条目规模小（<200 文件），关键词/INDEX 路由更可控、无额外依赖。
