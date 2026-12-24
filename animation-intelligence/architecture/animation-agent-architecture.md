# Agent 动画创作架构设计

- 设计日期：2026-12-24
- 依据：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\local-environment-inventory.md`、`current-animation-capability-audit.md`、`animation-toolchain-comparison.md`；Pi 1.11.0 官方文档 `skills.md`/`extensions.md`/`codemode.md`（本地安装目录读取）；LangChain Design Agent 公开架构（`https://www.langchain.com/blog/design-agent`，2026-10-27；仓库 `https://github.com/langchain-ai/design-agent`，Apache-2.0）。

---

## 1. 设计约束（本机事实）

1. Pi 是单主会话 Agent；技能按需加载（启动只广告 name/description/path）；`codemode` 可批量并行调用工具。
2. 当前模型 `workbuddy/deepseek-v4.1-flash` 支持图片输入（本轮 `read` 读图实测）；网关 126 个模型中 83 个支持 image input；**无音频/视频原生输入**。
3. 子 Agent 非内置，但有官方示例扩展 `examples/extensions/subagent/`（可单/并行/链式，独立 `pi` 进程、隔离上下文）。
4. 内存 5.89 GB（空闲 0.9–1.4 GB）：**不能**并行多个重型浏览器/渲染/模型进程；最多 1 个渲染任务，子 Agent 以文本推理为主、不做并行渲染。
5. 本地无 VLM/图像/视频生成模型；所有视觉模型能力经现有网关。
6. 工程能力（确定性渲染、检查、打包）已是 L3——架构应**复用它而不是重写**，同时把“创作判断/审片”补上。

---

## 2. 七种角色与职责边界

| 角色 | 核心职责 | 主要输入 | 主要交付物（文件化） | 停在哪 |
|---|---|---|---|---|
| **Animation Director** | 理解内容与受众；定创作目标与视觉策略；组织阶段；选技术路线；拍板是否进入下一阶段 | brief、约束、预算、前序评审结论 | `01-brief.md`、`02-directions.md`（≥2 个真方向）、里程碑计划、阶段放行决定 | 需要人批准方向/越界/花费 |
| **Visual Designer** | 艺术方向、构图、色彩、层级、形状语言、风格规范 | 选定 direction、brief、知识库视觉设计条目 | `03-style-spec.md`（色/字/间距/层级/构图策略/反套路约束） | 风格规范冻结 |
| **Storyboard Director** | 镜头列表、景别、镜头调度、衔接、旁白对应；animatic 组织 | style-spec、旁白时间轴、内容结构 | `storyboard.json`（分镜字段 + 事件时间）→ `animatic`（低清帧/带时长的粗剪）与 animatic 评审单 | animatic 通过 |
| **Motion Designer** | 动作设计、12 原则应用（预备/跟随/弧线/节奏）、缓动/时长参数、次级动作 | animatic、storyboard、动效知识 | `motion-spec.json`（每事件的起止、缓动、层级、次级）或直接写为常量表 | motion-spec 冻结 / 制作中随评审反馈修订 |
| **Animation Engineer** | 场景实现、资产组织、时间线、渲染、性能；确定性、探针/校验 | storyboard、style-spec、motion-spec | `index.html`/源码、`render.mjs` 产物、`dist/*.mp4`、测试与检查输出 | 自动检查通过并交付审片用帧/片 |
| **Visual Reviewer** | 独立检查画面/运动/连续/构图/重复/旁白匹配；提问题报告与可执行建议 | **只看 brief + storyboard + 成片/帧/指标，不看实现过程** | `review-NN.md`（问题、镜头号、类别、严重度、观察证据、可能原因、改进方向、是否影响叙事） | 给出 PASS/FAIL 结论供 Director 决定 |
| **Knowledge & Memory** | 知识库、案例、经验条目、失败分析、质量标准、基准结果、长期记忆 | 项目记录、评审、基准结果 | `knowledge/`（active/pending）、`lessons/`、基准台账；长期记忆只用 `memory_*` | 只做证实后沉淀 |

> 关键：**角色 ≠ 进程**。默认一个主会话按阶段“戴不同帽子”（顺序），但 **Visual Reviewer 必须是隔离上下文的独立评审**（推荐用子 Agent；退路是人工新开 pi 会话，把待审产物和 rubric 作为唯一输入）。理由：同一上下文的“自己评自己”会受实现理由污染与迎合偏差（LangChain 经验：把判断交给模型、把不可错流程交给代码；评审者自建逐帧检查）。

---

## 3. 组织方式比较与推荐

| 方案 | 上下文消耗 | 调用成本 | 协调复杂度 | 质量收益 | 本机可行性 | 结论 |
|---|---|---|---|---|---|---|
| A. 单 Agent 多 Skill（顺序角色） | 中-高（同一会话变长→压缩丢细节；每阶段产物文件化可控） | 1×（最低） | 低 | 低-中（自我评审偏差） | 现状即可 | **基础方案（Reviewer 除外）** |
| B. 主 Agent + 隔离 Reviewer 子 Agent（+可选 Builder 子 Agent） | 主会话轻；评审上下文独立且干净 | ~1.2–1.5×（评审只读帧+短 rubric，用较小/快模型） | 中（交接文件、明确权限、子 Agent 不改正式文件） | **高**（独立批评 + 可并行评审） | 需安装 `subagent` 示例扩展（后批准） | **推荐** |
| C. 固定多 Agent 团队（7 进程/常驻） | 每次交接都要重建上下文 | 3–8× | 高（协议/仲裁/冲突/成本管理） | 可能略高但边际递减；本机 RAM 5.9 GB 不适合并发进程 | 弱 | 不采用 |
| D. 混合（单 Agent 制片 + 子 Agent 评审/检索/度量） | 同上 B，子 Agent 仅做**独立任务**（评审、跨案例检索、定量实验） | 1.2–1.6× | 中 | 高 | 可 | **与 B 等价，落地为 B** |

**推荐架构：D→B 的“Director-led 单主会话 + 隔离评审 + 确定性检查器”**：

```text
用户 brief + 约束
      │
      ▼
┌───────────────────────────────────────────────────────────────┐
│ 主 Pi 会话（Director 模式；加载 animation-director skill）      │
│  阶段0 Content Analysis → 阶段1 Creative Direction（≥2 方案）  │
│  → 阶段2 Storyboard → 阶段3 Animatic → 阶段4 Assets            │
│  → 阶段5 Production → 阶段6 Visual Review 触发 → 阶段7 Iterate  │
│  → 阶段8 Final Render & Delivery                               │
│  单会话内按阶段切换技能/视角；每阶段读写带编号的项目文件         │
└───────────────┬───────────────────────────────────────────────┘
                │ ①只读产物（brief/storyboard/联系表/关键帧/指标 JSON）
                ▼
┌───────────────────────────┐      ┌─────────────────────────────────────┐
│ 独立 Reviewer（子 Agent）  │      │ 确定性检查器（Python/Node/FFmpeg）    │
│ 全新上下文；rubric 固定    │      │ layout/geometry/OCR/diff/ffprobe/    │
│ 只读；必须给证据+定位       │◀────▶│ freeze/black/color/asset/determinism │
│ 输出 review-NN.md（不改代码）│      │ 结果进 review 包（机器可读 JSON）     │
└───────────────────────────┘      └─────────────────────────────────────┘
                │
                ▼
       主会话按严重度修复 → 重新审查 → 直到 gate PASS（或交人工）
                │
     人类（用户）批准：方向 / 预算 / 例外 / 终验
                │
   知识沉淀：项目 lessons → (验证后) knowledge / memory_*
```

### 为什么不是“七个子 Agent”？

- 开销：每次子 Agent 启动都是新 `pi` 进程，需重读 brief/技能；在本机反复启动成本高。
- 本机资源：子 Agent 虽主要文本，但并发多个会争 RAM；渲染期间尤其危险。
- 角色边界本来就靠**文件化工件**（brief/directions/storyboard/motion-spec/review）保证，而不是靠独立人格。
- 只有“独立评审”需要真正隔离上下文；其余角色顺序执行、产出物可审。

### 推荐的上下文与文件纪律

1. 每个阶段只把**当前阶段产物 + 上一阶段冻结文件**放入上下文；不要重贴整部历史。
2. 角色提示（技能）只写“怎么判断/怎么做/产出格式”；长知识放 `knowledge/`，按需读 2–4 个条目。
3. 主会话在阶段切换时写 `handoff.md`（目标/事实证据/已完成/未决/下一步），以便压缩或中断后恢复。
4. 渲染/长任务期间不启动子 Agent 并行；先完成渲染，再由 Reviewer 读帧。
5. 子 Agent 权限：只读项目目录与 `reports/`；**不得改源码/正式资产**；在报告中写结论与证据。主 Agent 才改代码。

---

## 4. 技能（Skills）组织建议

设计原则（沿用 Pi 的 Agent Skills 规范与本机资产仓库约定：技能唯一源在 `C:\tools\agent-skills`）：一个技能对应一个“工作”，不是“主题百科”；description 写清何时用/何时不用；每个技能 ≤ 150 行主文件 + references/scripts 按需读；同一知识只在一处（知识库），技能引用路径。

现有可复用技能：`javascript-animation`（Canvas 单文件+自检）、`animation-principles`（缓动/时长/12 原则）、`explainer-video`（解释片结构/Remotion 流程）、`blender`、`browser`、`computer-use`、`agent-toolkit`。

**建议新增（P2 实施；本阶段只设计）：**

| 技能（工作名） | 何时触发 | 包含什么（主文件+引用） | 不负责什么 |
|---|---|---|---|
| `animation-director` | 任何新动画项目/基准任务；模糊 brief 进入 | 工作流阶段与 gate；≥2 视觉方向的模板与评审；受众/目标/约束；范围削减；技能路由 | 不写具体视觉设计规范（引用 `visual-design`） |
| `visual-design` | 定风格/版式/配色/层级时 | 构图/层级/色彩/形状/材质/节奏检查表；风格规范模板（`style-spec.md`）；反套路清单（anti-AI-slop）；本机色板/对比度基线 | 不写动画时序（引用 `animation-principles`） |
| `storyboard-animatic` | 把内容/旁白转镜头与 animatic 时 | `storyboard.json` 字段规范（含 camera path/ease/event/transition）；animatic 制作与检查；节奏/连续性规则；与 VO 对齐 | 不写最终渲染实现（引用 `javascript-animation`） |
| `scientific-visualization` | 科学/工程/数据题 | 准确性边界（示意 vs 实测、单位/尺度/比例）；结构化科学图元（离子/膜/装置/图表）规范；必须标注；证据台账要求 | 不替内容脚本（脚本仍以来源证据为准，Zotero 文献库） |
| `visual-reviewer` | 每次进入 Review、以及基准评分 | 双轨审查协议（先机器指标再 VLM 审片）；rubric 与问题分类/严重度；证据要求（镜头号+帧号+坐标+现象）；防迎合/防编造；报告模板；不修改代码 | 不给“创意表扬”，只给可核验问题与结论 |
| `motion-craft`（升级/补充 `animation-principles`） | Motion Designer 阶段；诊断僵硬/廉价运动 | 12 原则在科学/工业动画的应用；配方（anticipation/follow-through/arc/stagger 参数）；核心实现参考（缓动/弹簧/路径采样）；反例 | 不建立新的技术栈 |

> 共新增 5 个技能，升级现有 1 个（不另建 `animation-engineer`：`javascript-animation`+工程惯例已覆盖；不另建 `knowledge-manager`：是后台规则不是任务）。**先做 4 个（director/visual-design/storyboard-animatic/visual-reviewer）并跑通基准后再扩**。如发现与现有技能重叠，优先合并而不是堆叠。

---

## 5. 目录结构（未来工作区，本阶段不创建）

建议位置：`C:\Users\ChangGuanDaoRen\Desktop\animation-intelligence-workspace\`（暂定名 `animation-lab`；与正式项目、研究目录分离；新建 git 仓库，后续经用户批准后创建）。

```text
animation-lab\
├── README.md                     # 工作区说明、命令、纪律
├── AGENTS.md                     # 本工作区规则（阶段门禁、文件所有权、禁止项）
├── agents\                       # （可选）Reviewer 子 Agent 配置（若安装 subagent 扩展）
│   └── visual-reviewer.md        # 角色/只读权限/输出格式
├── skills\                       # 与 C:\tools\agent-skills 同步的技能草稿/说明（唯一源仍为资产仓库）
├── knowledge\                    # 见 knowledge-system 文档目录（INDEX + 10 域）
├── references\                   # 参考案例（30–50 拆解）、优秀作品/文档引用（含 URL/日期）
├── tools\                        # 可复用确定性工具（Python/Node）
│   ├── capture_frames.mjs        # HTML 逐帧/关键帧/联系表截图（Playwright-core）
│   ├── contact_sheet.py          # ffmpeg/Pillow 拼图与标注
│   ├── frame_metrics.py          # 覆盖率/重心/对称/色数/亮度/差分
│   ├── layout_check.mjs          # 文本×文本/文本×keep 碰撞（从 vanadium 抽象）
│   ├── text_ocr.py               # tesseract 抽查文字（可选）
│   ├── video_probe.py            # ffprobe：时长/帧数/编码/像素格式/色彩四标签/AAC
│   ├── generate_review_packet.py # 汇总指标+联系表+VLM 审片输入包
│   └── check_contract.py         # 基准/交付契约检查（帧数/时长/命名/资产）
├── engines\                      # 渲染后端（初期直接复用 Canvas 单文件范式 + capture_frames）
├── assets\                       # 经过验证的图元/组件/纹理/配色（可复用）
├── benchmarks\                   # 7 个基准任务：brief、runs/、scores/、human verdicts
│   ├── tasks\T1..T7\brief.md
│   ├── runs\<date>-<model>\<task>\...   # 不入库大文件（gitignore）
│   └── scores\*.json / *.md
├── workflows\                    # 阶段模板：brief/directions/style-spec/storyboard/animatic/review
├── templates\                    # 起手 HTML 模板、storyboard schema、review 模板
├── reports\                      # 每次评审报告、项目 QA 报告
├── experiments\                  # 一次性试验（含 Motion Canvas/three.js pilot），失败也保留结论
├── projects\                     # 未来正式动画项目（各自子目录）
├── docs\                         # 工作区操作手册
└── temp\                         # 临时帧序列/渲染（.gitignore，定期清理）
```

与 Pi 的衔接：
- 技能位置：`~/.pi/agent/skills/<skill>/SKILL.md`（由 `C:\tools\agent-skills` 经同步部署，不在现场改）。
- 记忆：`memory_*` 工具写 `C:\my\memory`；只写跨项目稳定偏好/决策，不写项目进度。
- 工作区资料：全部在 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`（项目文档/知识/基准），不塞进全局 AGENTS.md（`pitfalls.md`：`.pi/agent/AGENTS.md` 每轮全量注入，保持短）。
- 单项目如需要专属规则：放 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<proj>\AGENTS.md`（只对该目录生效），并遵守本机目录约定。

---

## 6. 模型使用与成本策略

- 生成/实现/评审都走现有 `ai-gateway-hub`（不新增 provider、不调用付费 API）。默认模型保持用户现有设置（不擅自换）。
- 评审可选用网关里另一个支持 image 的模型（83 个可选，P2 由用户确认后选 1–2 个作为 Reviewer），降低“同一模型自评”偏差；**不在本轮修改任何模型配置**。
- 预算纪律：每次 benchmark run 前估算调用次数/图片张数并记录在 run 元数据；一次渲染期间不跑其它模型任务；token/图片量上限写进任务 job。
- 上下文成本控制：评审只发「缩略联系表 + 5–8 关键帧 + 指标 JSON + rubric」，不发全量视频/全分辨率序列；实现阶段不反复贴大段代码（读文件按需）。

---

## 7. 可靠性与失败处理

| 风险 | 处理 |
|---|---|
| 自评放水/编造 | Reviewer 隔离；必须给帧号/坐标/现象；机器指标先行；人工抽样校准；用“植入缺陷帧”测试 Reviewer 命中率 |
| 模型趋同/套路化 | 多方向门禁 + 多样性签名记录 + 反套路清单 + 基准反重复测试（`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`） |
| 代码/渲染损坏正式文件 | 所有输出写工作区 `temp`/候选文件，验证通过后原子替换；正式文件只由 Final Render 阶段写 |
| 上下文/会话中断 | 每阶段落盘 handoff + 编号工件；可从文件恢复 |
| 资源耗尽 | 渲染串行；图片先缩到长边 ≤1600–2000 px 再送给模型；`temp` 配额与清理由脚本管 |
| 子 Agent 失控/写文件 | 子 Agent 只读、工具白名单；如果无法在扩展层限制，就只给它一个目录的读权限并检查其 git status |
| 规则过期（模型升级后变笨约束） | 每次换模型重跑基准；`deprecated` 规则移出强制列表（LangChain 的 Bitter Lesson） |
