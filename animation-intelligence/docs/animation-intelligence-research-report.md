# 动画创作智能体能力体系：研究报告（总体）

- 日期：2026-12-24
- 研究性质：Research & Architecture Design（只调研与设计；未改正式项目、未安装软件、未购买/调用付费服务）
- 关联文档：
  - 环境盘点 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\local-environment-inventory.md`
  - 现有能力审计 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\current-animation-capability-audit.md`
  - 知识地图 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-knowledge-map.md`
  - 技术栈比较 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-toolchain-comparison.md`
  - Agent 架构 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-agent-architecture.md`
  - 知识系统 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-knowledge-system.md`
  - 制作工作流 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-production-workflow.md`
  - 视觉质量审查 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\visual-quality-assurance.md`
  - 能力基准 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`
  - 本机实施方案 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\local-deployment-plan.md`
  - 分阶段路线图 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\implementation-roadmap.md`
  - 来源清单 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\references.md`
  - 案例研究状态与计划 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-case-studies.md`
  - 执行摘要 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\animation-intelligence-executive-summary.md`

---

## 1. 研究背景与问题

用户当前的 Pi Agent 已能：用 Canvas 2D 纯函数代码逐帧生成 1080p 动画、调用 FFmpeg/浏览器完成编码与发布，并有很强的文件/契约/测试工程能力。但它制作 `vanadium-frontier-animation` 时暴露出一个结构性问题：

> **它能把“讲清内容的信息图画出来”，却还不能像动画导演/设计团队那样“选择并创造一种视觉表达、判断其好坏、发现并修正自己的套路，再从失败中变强”。**

本轮要回答的不是“还缺哪个软件”，而是如何让 Agent 获得**跨题材、跨风格、跨技术路线的动画创作能力**，并在本机（Dell Vostro 3405 / Ryzen 5 3500U / 5.89 GB RAM / 2 GB 核显 / 48.5 GB 可用盘 / 无 CUDA/ROCm）真实可执行、可验证、可证明提升。

---

## 2. 本机事实（与创作直接相关）[实测]

| 项 | 读数 | 对方案的影响 |
|---|---|---|
| CPU/内存 | Ryzen 5 3500U 4C8T，5.89 GB RAM，空闲常仅 0.9–1.4 GB | 所有重型任务必须串行；本地大模型/并行多 Agent/多 Chrome 不可行 |
| GPU | AMD Radeon 核显 2 GB 共享；无 CUDA/ROCm/HIP；Vulkan/DirectML DLL 存在但无可用计算栈 | 不做本地扩散/VLM；WebGL2 在 Chrome 可用（ANGLE AMD D3D11，实测） |
| 渲染/编码 | Chrome 逐帧+FFmpeg 路径：2596 帧约 5 分 05 秒（0.12 s/帧，既有项目实测）；FFmpeg 9.1 含 libx264/AMF 等；AMF 60 帧 1.93 s/4.43 MB vs x264 2.01 s/2.36 MB | 浏览器帧驱动为主力；交付用 libx264+BT.709；AMF 只可做预览候选 |
| Blender | 已装 5.3.0（0.92 GB）；`-b --python` 可用；Cycles CPU 1080p 16spp **69.59 s/帧**、EEVEE 1080p **9.16 s/帧**；无 GPU 计算设备 | Blender 只做静帧/参考/低清 previs，不做 2596 帧长片渲染 |
| 软件 | Node 26.13.1、Python 3.13.17（numpy/Pillow/scipy/matplotlib/onnxruntime）、Chrome/Edge 159、Tesseract 5.5.3+chi_sim、ImageMagick 7.1.2、playwright-core 1.66.1（仅 vanadium 项目内）、Git、Tesseract | P0–P2 无需新软件；只需工作区局部 `playwright-core` |
| 未装/不可用 | 无 Ollama/llama.cpp/本地模型；无 torch/cv2/manim；无 Docker 可用引擎；无 Inkscape/AE；无图像/视频生成 API | 本地视觉模型不纳入；视觉审查走现有网关 VLM |
| Pi Agent | Pi 1.11.0；`PI_PROVIDER=ai-gateway-hub`，当前 `workbuddy/deepseek-v4.1-flash`；网关目录 126 模型、83 个含 image 输入；**`read` 读图实测成功**；无音频/视频原生输入；技能按需加载（12 个）；codemode 并行可用；`subagent` 仅有官方示例扩展未安装 | Agent 已“看得见静帧/拼图”，但“不能看视频/听声音”；需要抽帧+指标+隔离评审方案；子 Agent 安装需批准 |

---

## 3. 当前动画能力审计结论（案例：`vanadium-frontier-animation` @ `9b9aae2`）

| 维度 | 等级 | 关键证据 | 缺陷 |
|---|---|---|---|
| 动画导演 | **L1** | 13 镜一镜一句；单一纸面教科书风格；无多方向记录（`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\10`） | 只有一套视觉公式；无 direction options；无注意力/节奏曲线设计 |
| 视觉设计 | **L2** | 语义价态色（V²⁺/V³⁺/V⁴⁺/V⁵⁺）、对比度 5.33、纸面纹理；13 张静帧前景覆盖率 6.5–26.3%（均值 13.3%）、质心平均偏移 0.028W/0.051H | 主体偏小、重心几乎全居中；无明暗/景深/材质/层次手段（shadow/blur/radial=0） |
| 动画技法 | **L1.5** | 只有 `easeOut`/`easeInOut` 2 个缓动；`rv()` 淡入 95 次；`alpha` 109 处；rotate/translate/bezier=0；有确定性 `ionField`/`pipeFlow` | 淡入依赖；无 anticipation/follow-through/overshoot/spring/形变/弧线路径/复合编排 |
| 镜头语言 | **L1** | 13/13 镜相机中心恒 (960,540)；12 镜 1.0→1.05–1.10 轻推，1 镜轻拉；硬切；无转场/视差 | 无摇移/俯仰/环绕/视差/长镜头/转场；镜头运动不可感知 |
| 动画工程 | **L3** | `draw(frame)` 纯函数、零外部资源、2596 帧可 seek、124 项 Python 测试、33 项浏览器检查、18 项色彩检查、M12 事务化发布、1 fps 差分 87 张无冻结秒（max diff 30.63） | 检查只覆盖“正确性”；无画面/运动/构图质量检查；工具是项目专属不可复用 |
| 视觉审查 | **L1** | 人工指定静帧/联系表/暂停帧；无 VLM 审片记录、无 rubric、无视觉回归；`layout-check` 只查文字碰撞 | 没发现“13 镜同版式/重心全居中/淡入套路”——因为检查表里没有这些问题 |

**根因**：① 缺少“生成→可见→评价→修改”的闭环（能看静帧，但没把审片做成步骤/规则/产物）；② 技能里的动效知识没有进入实现（写了 12 原则却只用 2 个缓动）；③ 无多样性门禁导致模板惯性；④ 故事板/相机数据模型本身只有 cx/cy/k；⑤ 缺可复用工具/组件/案例库。

---

## 4. 专业知识体系（研究结论）

完整内容见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-knowledge-map.md` 与 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-knowledge-system.md`。要点：

1. **视觉设计**知识要写成“用途/判断/实施/边界”四段：构图、层级、色彩语义、形状语言、空间透视、景深光影、材质、节奏、信息密度。
2. **12 原则去卡通化**：Squash/Stretch、Anticipation、Staging、Straight/Pose、Follow-through/Overlap、Slow in/out、Arcs、Secondary Action、Timing、Exaggeration、Solid Drawing、Appeal——在科学/工业/教育动画里重点用 Staging（一帧一焦点）、Timing（节奏与阅读时间）、Follow-through/Overlap、Arcs、Secondary Action；**禁止**拿形变/夸张改科学事实；示意图必须标注；数据不得造假；角色/拟人不能替代机制。
3. **镜头语言**：景别、推拉摇移跟升降、视差/遮挡/透视、转场语义、宏观↔微观连续镜头、蒙太奇节奏——当前的 `storyboard.json` 需扩字段支持。
4. **技术知识**：Canvas 2D / SVG（主）/ WebGL2（可选）/ Three.js（未来 3D）/ 2.5D 分层；粒子=有规则系统（非装饰）；物理=简化可复现模型；渲染=帧纯函数+FFmpeg 色彩四标签；路径/遮罩/程序化/时间线。
5. **科学可视化**：分子/离子/膜/电化学/流体/机械/数据/实验；明确“示意 vs 实测 vs 作者解释”；单电池结果不得推商业电堆；比例尺/单位/误差随图标注（沿用 vanadium 的证据台账纪律）。
6. **知识库规范**：单一来源 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\`；10 域 + INDEX；front matter 含 source/evidence_level/verified_at/applies_to/not_for/status；pending→两次复现→active→模型升级复审/deprecated；技能只引用不复制；不建向量库（条目少，INDEX+关键词更可控）。

---

## 5. 工具生态与选型（本机适配结论）

详细 13 维比较见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-toolchain-comparison.md`。调研日期 2026-12-24，版本/许可来自 npm + GitHub API + 官方文档。核心事实：

- **Canvas 2D**：保留主力（零依赖、0.12 s/帧、高可控）。**SVG**：同页优先纳入（可编辑矢量/文字测量）。**WebGL2**：Chrome 实测可用，按需自写。**Three.js 0.188.0 MIT**（122,499★）：3D 需求出现再引入（本机 iGPU 中低性能）。**2.5D 分层**：方法，无需软件，优先纳入。
- **Motion Canvas 3.17.2 MIT**（21,601★，pushed 2026-07-02；npm 最后发布 2024-12-14/modified 2025-02-16）：官方文档渲染为编辑器按钮→图片序列→FFmpeg；未查到官方 headless CLI 文档/包；适合信息型矢量+旁白同步但引入 TS/Vite 分叉。**暂不引入，P3 可做单题 pilot**。
- **Remotion 4.0.551**：活跃（81,264★）；自定义许可（个人/小公司免费，大公司需许可）；React+Chromium，官方 CLI `remotion still/render`；依赖重；**暂不引入**。
- **GSAP 3.15.1**：Standard no-charge 许可（非开源，有“禁止用于免代码动画工具”等限制）；有状态时间线与帧纯函数/逐帧渲染冲突；**不需要**。
- **anime.js/Lottie**：暂不引入；**D3 7.9.2 ISC / Vega-Lite 6.5.0 BSD-3**：数据专项时可选；**Manim CE 0.22.1**：未装，Windows 依赖链重，未来公式动画专项再评估。
- **Blender 5.3.0**（已装，GPL）：可选离线静帧/参考/低清 previs；性能见 §2。
- **FFmpeg 9.1 / Playwright-core 1.66.1 / Tesseract 5.5.3 / Python 科学栈**：全部保留必需。
- **VLM 审查**：用现有网关（83/126 image input）；**不装本地 VLM**（内存/GPU 不足、无运行时）；**不用图像/视频生成 API**（未授权付费、可控性/科学准确/一致性差；未来仅可作情绪板参考且需批准）。
- **方法参考**：LangChain Design Agent（2026-10-27 官方博客 + `langchain-ai/design-agent`，Apache-2.0，847★）（不搬代码）。可迁移结论：taste 来自上下文（设计原则+反 slop 规则+反馈推理）；给 Agent 一台“设计师电脑”（工作区+工具+能检查自己的渲染）；用代码强制顺序（storyboard→animatic→production）与可度量 gate；技能按工作域组合而非百科；知识集中 wiki；规则随模型升级删除（Bitter Lesson）；独立/异步子 Agent；快慢双循环记忆（每次 ≤5 条带证据 lesson，定期合并入技能/知识）。其自报成本（median $0.50/请求，早期 $8）仅作他方经验，未在本机复现。

---

## 6. Agent 架构（结论）

见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-agent-architecture.md`。

- **推荐**：**单主会话（Director 模式，按阶段调用技能）+ 确定性检查工具 + 隔离上下文的独立 Reviewer 子 Agent**（安装 Pi 官方 `subagent` 示例扩展；退路=人工新会话评审）。
- 角色：Director / Visual Designer / Storyboard Director / Motion Designer / Animation Engineer / Visual Reviewer / Knowledge & Memory——不是 7 个常驻进程；只有 Reviewer 强制隔离上下文，其余角色按顺序在同一主会话中切换并由**文件化工件**交接。
- 原因：本机 RAM 仅 5.9 GB、Pi 无内置多 Agent、子 Agent 每次启动重读成本；单 Agent 自评有利益冲突。比较表见架构文档 §3。
- 新技能（首批 4 + 升级 1，后补 1，资产源 `C:\tools\agent-skills`）：`animation-director`、`visual-design`、`storyboard-animatic`、`visual-reviewer`；升级 `animation-principles`；P2 末补 `scientific-visualization`。`javascript-animation`/`explainer-video`/`blender`/`browser` 等保留。
- 上下文纪律：工件文件化；每阶段只读当前所需；知识按需 2–4 条；图片先缩到 960×540/联系表；渲染时不做并行模型任务。

---

## 7. 制作工作流（结论）

见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-production-workflow.md`。Stage 1 Content Analysis → 2 Creative Direction（**≥2 个概念级真方向**，各配真实样帧）→ **GATE 1 人批准方向** → 3 Storyboard（扩展相机/事件/转场字段）→ 4 Animatic → **GATE 2** → 5 Asset Production → 6 Animation Production → 7 Visual Review（机器→隔离 VLM→抽样人）→ **GATE 3** → 8 Iteration（根因+同类全片扫描+回归）→ 9 Final Render & Delivery（提升前探针/原子写入）→ **GATE 4 人工终验**。

关键改进：
- 方向必须先于制作；分镜先于代码；animatic 先于正式渲染（防“贵的方向错误”，参考 LangChain 自述成本经验）。
- **顺序由代码/脚本强制**（缺 direction 样帧/animatic 文件/评审包就不能进下一阶段），判断由人/模型负责。
- 每个改动必须做“根因 + 跨镜同类扫描”，避免只修一个点。
- 项目专属目录 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<proj>\`，编号工件（01-brief … 08-review）不覆盖旧版。

---

## 8. 视觉质量审查（结论）

见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\visual-quality-assurance.md`。**三轨**：
- **A 自动**（16 项）：边界/文字碰撞/图形遮挡/关键坐标/轨迹连续性/时长/跳变闪烁/冻结黑帧/视频规格与色彩四标签/渲染完整性/零外部资源/OCR 对照/视觉指纹多样性/对比度/确定性回归（SSIM）。
- **B 隔离 VLM Reviewer**：输入 brief+storyboard+2 fps 联系表+每镜起中末/转场关键帧+指标摘要（**不给源码与作者解释**）；必须给“镜头/帧号+现象+证据+原因+方向+严重度”；回答“哪镜最弱/是否重复/能否预判下一镜/旁白匹配/无法判断项”；100 分 rubric（与基准共用）。用 10 项植入缺陷校准，召回≥8/10 方可上线；人工抽查校准（分歧>10 分以人工重评）。
- **C 人工**：GATE1 看方向；GATE3 抽样看成片；GATE4 终验（内容/审美/投影音响）。不让人做低级寻找。
- 局限明示：本机 Agent 不能看实时播放/不能听音频；节奏靠联系表+时间表推断；音频验收保持人工（可借鉴 vanadium 的听检工作台）。

---

## 9. 能力基准测试（结论）

见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`。

- **7 项独立任务**：T1 复杂物体登场、T2 机械结构运转、T3 微观粒子运动、T4 连续结构变形、T5 数据可视化、T6 宏观到微观连续镜头、T7 完整科学解释镜头。
- 每题强制交付 8 类工件（≥2 方向/风格说明/分镜/animatic/成片/自审/独立评审/修改记录）；1080p30；单题渲染 ≤5 分钟；不付费、不外部素材。
- 100 分 7 维（权重 20/15/20/15/15/10/5）；**自评不计通过**；独立 Reviewer 评分 + 人工抽查（首轮全 7 题）/分歧规则。
- **反重复 R1–R9**：版式结构复用、重心全居中、淡入占比、缓动/镜头单一、基础形状依赖、跨题视觉相似度、无物体交互、风格同质等——任一红线失败即未通过。
- 门槛：单题 ≥75、维度 ≥50% 权重、无 blocker/critical；**正式项目解冻门槛**：7 题平均 ≥80、任一题 ≥65、反重复全过、QA 植入缺陷召回 ≥8/10、人工认可。
- 提升证明：基线轮（现有 3 技能）vs 干预轮（v1 技能/知识/工具）同模型同题；平均 ≥8 分提升或 ≥2 维显著改善且无回归；否则只写“未证明提升”。

---

## 10. 本机实施方案摘要

见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\local-deployment-plan.md`（15 个决策全文）与 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\implementation-roadmap.md`。核心：

1. **建独立工作区** `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`（git，P0 经批准后建；研究文档留在本目录并复制入工作区 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\research\`）。
2. **不需要系统级软件安装**：唯一新增是工作区局部 `npm i -D playwright-core@1.66.1`（14 MB, 无管理员）；后续可选 `three`（MIT）/Motion Canvas 试验（独立目录）；其余（Remotion/GSAP/Manim/本地模型/图像生成/付费 API）暂不引入。
3. **阶段**：P0 工作区（0.5 天）→ P1 QA 工具+评审协议+植入缺陷（2–3 天）→ P2 知识 v1+技能 v1+隔离 Reviewer（批准）+7 题 brief+2 题试点（3–5 天）→ P3 两轮 7 题基准+反重复+人工（1–2 周）→ 门禁 → P4 持续进化/正式项目。
4. **成本**：软件/订阅/付费 API = 0；成本仅在现有网关的模型调用（P2–P3 需用户确认额度）+ CPU 时间 + 磁盘（P0–P2 <1 GB，P3 temp 1–5 GB 需清理）。
5. **需要用户批准的事项**：创建 `animation-lab`；工作区局部 npm 安装；复制 Pi 官方 `subagent` 示例扩展并新增 `visual-reviewer` agent；确认模型额度/Reviewer 模型；将技能 v1 写入 `C:\tools\agent-skills` 并同步。其余无需逐项询问。
6. **保持边界**：不改 `vanadium-frontier-animation` 任何文件（本轮只读；其 git 状态仍只有既有未跟踪 `PROMPT-for-gpt.txt`，最近提交 `9b9aae2` 未动）；不写 `C:\my\memory`；不买任何东西；不开端口；不改系统环境。

---

## 11. 最终结论（对 15 问的一句话答案）

1. 技术栈：Canvas 2D 纯函数 HTML + SVG + Playwright/Chrome 逐帧 + FFmpeg（保留）；2.5D 优先于 3D；Three.js 按需。
2. 架构：单主会话（Director+多技能）+ 确定性工具 + 隔离 Reviewer 子 Agent。
3. 技能：新增 `animation-director`、`visual-design`、`storyboard-animatic`、`visual-reviewer`，升级 `animation-principles`，后补 `scientific-visualization`。
4. 知识库：`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\` 10 域 + INDEX + 严格来源/生命周期；不建向量库。
5. 独立工作台：需要（`animation-lab`），不放进正式项目。
6. Motion Canvas：暂不引入，P3 可单题 pilot。
7. GSAP：不需要（帧确定性/许可原因）。
8. Blender：纳入但仅作离线静帧/参考/previs；不做本机长片渲染。
9. 本地视觉模型：不需要；用现有网关视觉模型（83/126 含 image）+ 人工。
10. 让 Agent 看见并审查：抽帧/联系表→`read` 图片；自动指标+布局碰撞+OCR+探针；隔离 Reviewer 看 packet 出带证据报告；不能看/听的显式交人工。
11. 防套路：≥2 方向门禁 + 视觉指纹 + 反套路清单/规则 + 基准 R1–R9 红线 + Reviewer 必答项。
12. 经验：快慢双循环（候选→两次验证→active→模型升级复审/deprecated）；知识/项目/记忆三层分离。
13. 基准：7 题 + 8 类工件 + 100 分 7 维 + 反重复 R1–R9 + 独立评审/人工抽查 + 植入缺陷校准。
14. 解冻正式制作条件：P3 门禁（avg≥80、min≥65、反重复全过、QA≥8/10、人工认可）+ 工具/技能/知识 v1 提交。
15. 现在建：工作区/QA 工具/知识 v1/4+1 技能/题与评审流程/2 题试点/7 题两轮；暂缓：新引擎/3D/本地模型/图像视频生成/多 Agent 并发/全量案例/付费服务。

**总体判断**：本机缺的从来不是“更多软件”，而是**把 Agent 已有的看图能力、工程能力和视觉知识组织成可强制验收的创作流程**。只要完成 P0–P2（约 1 周内），就能用可重复的 7 题基准与反重复红线检验是否真的变强；不达标就不解冻正式项目，不把“写了文档/装了工具”当成能力提升。
