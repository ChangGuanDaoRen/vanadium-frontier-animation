# 本机实施方案（Local Deployment Plan）

- 日期：2026-12-24
- 状态：**Research & Design 阶段，未执行任何安装/配置/改造**；本文是交用户审核的执行蓝本。
- 输入依据：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\local-environment-inventory.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\current-animation-capability-audit.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-toolchain-comparison.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\*.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`。
- 本轮研究产物目录：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\`（不修改正式项目 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation`，不修改 `C:\tools\agent-skills` 与 `~/.pi/agent`）。

---

## 1. 明确推荐：15 个决策（直接给方案，不把选择推回用户）

> 每项格式：**推荐 → 理由 → 替代 → 不选它的原因 → 资源/风险 → 验收**。除非用户否决，后续阶段直接按此执行。

| # | 问题 | 推荐 | 为什么 | 替代/放弃与理由 | 资源/风险 | 验收方法 |
|---|---|---|---|---|---|---|
| 1 | 本机最适合的动画技术栈 | **Canvas 2D 纯函数帧驱动单文件 HTML + 同页 SVG**；Playwright-core+Chrome 逐帧截图；FFmpeg libx264（BT.709 四标签）+AAC；Python numpy/Pillow/FFmpeg 度量；**2.5D 分层/视差**作为空间手段 | 本机已跑通（2596 帧 ≈5 分 05 秒）；零依赖、确定性、可逐帧诊断；Chrome WebGL2 可用但无 CUDA/ROCm；内存仅 5.9 GB 不宜重框架/并行渲染 | three.js（真实 3D 需求时、vendored MIT）；Motion Canvas/Remotion 暂不引入 | 内存 0.9–1.4 GB 空闲→串行渲染；磁盘 48.5 GB 足 | 新工作区 1 个 10 s 样片路径跑通、探针通过、渲染 ≤3 分钟；QA 工具可抽帧/度量 |
| 2 | Pi Agent 的组织架构 | **单主会话（Director 模式）+ 按阶段切换技能/角色 + 确定性脚本门禁 + 隔离的独立 Reviewer（子 Agent；需批准后安装官方示例扩展，退路=人工新开会话）** | 当前 Pi 无内置子 Agent；官方 `examples/extensions/subagent` 可隔离上下文；本机 RAM 不适合 7 个并发 Agent；自评有利益冲突，只有评审需真正隔离 | 7 个子 Agent 团队（协调/成本/RAM 不可行）；纯单会话（自评无效） | 子 Agent 每次启动约重读 brief；模型成本约 1.2–1.5×；需用户批准改 `~/.pi/agent` | Reviewer 在新上下文只看 packet 产出带证据报告；植入缺陷召回 ≥8/10 |
| 3 | 应创建哪些 Skills | **首批 4 个新增**：`animation-director`、`visual-design`、`storyboard-animatic`、`visual-reviewer`；**升级** `animation-principles`→加科学/工业动画应用与运动配方（`motion-craft` 条目）；`scientific-visualization` 在 P2 末补。资产源统一在 `C:\tools\agent-skills`，不直接改 `~/.pi/agent/skills` | 覆盖审计发现的 P0 缺口（方向/构图/分镜/审片）；避免堆技能；现有 `javascript-animation`/`explainer-video` 保留复用 | 一次建 10+ 技能（上下文噪音、维护灾难）；不建新技能只用现有（P0 缺口无解） | 每个技能 ≤150 行主文件+引用；改后 `/reload`；同步走 agent-config | 每个技能在基准任务中被实际加载并改变产出；description 能被路由测试命中；无重复内容 |
| 4 | 应建立什么知识库 | **`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\` 10 个域 + INDEX 路由 + 条目 front matter + pending→active→deprecated 生命周期**；知识/技能/项目/记忆分层；检索靠 INDEX+关键词；不建向量库 | 本机内存/模型不适合 embedding 检索；条目 <200 文件；LLM 上下文有限，按需读 2–4 条；LangChain 经验：知识集中、规则可过期、品味进原则 | 向量库/RAG 服务（重、无本地 embedding）；全量塞系统提示（爆上下文） | 写库需校验脚本；模型升级后需复审规则 | `kb_check.py` 通过；基准回归显示目标问题类下降或 pending 被淘汰；每条 active 有来源/日期 |
| 5 | 是否需要独立动画工作台 | **需要**：新建独立 git 仓库工作区 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`（P0 经批准创建）；**不是**正式动画项目目录，也不放本调研文档副本之外的东西 | 正式 `vanadium` 项目冻结、且其工具是项目专属；研究文档是蓝图，不是运行工作区；知识/工具/基准需要稳定根目录 | 直接在 `vanadium` 加目录（污染冻结项目）；直接用 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence` 干活（研究和执行混在一起、C:\central 有既有脏状态） | 新增约 200–600 MB（不含帧/成片；temp 另外清）；git 仓库本地即可 | 工作区可 `git init`+README/AGENTS；P1 工具在示例项目上跑通 |
| 6 | Motion Canvas 是否值得引入 | **现在不引入；列为 P3 可选试验（只在一道基准任务上对照，用后评估去留）** | 官方文档：TypeScript generator + 编辑器实时预览，面向信息型矢量动画与旁白同步；渲染走编辑器 RENDER 按钮导出图片序列（未见官方 headless CLI 文档）；`@motion-canvas/*` 3.17.2（npm 最后发布 2024-12-14、modified 2025-02-16；仓库 21.6k★，2026-07-02 推送）；引入要 TS/Vite 脚手架，与现有纯函数 HTML 路线分叉 | 立即安装纳入主栈（新依赖+工程迁移，收益未证）；永远不用（若 P3 对照明显好则用） | 若试：局部 npm 安装约几十–200 MB；无管理员 | 对照实验：同题同模型，比较分数/问题数/工时；不显著优于现有路径就归档结论并卸载 |
| 7 | GSAP 是否有必要 | **不需要** | 默认按真实时间播放的有状态时间线，与“帧纯函数可 seek/逐帧渲染”冲突；本机已有 2 个缓动函数但完全可扩写精确 cubic-bezier/spring；GSAP 3.15.1 为标准“no charge”许可（非 OSI 开源，且限制用于“免代码动画工具”类产品） | 需要专业 DOM/SVG 时间线时可选（如以后做交互网页）；anime.js 同类不选 | 省一依赖；避免许可/时间线状态风险 | 基准中动作自然度通过自写 easing/路径/配方达标；无需引入 |
| 8 | Blender 是否纳入 | **纳入，但定位为“可选离线 3D 静帧/参考/低分辨率 previs 工具”**，已装 5.3.0，不用于整片渲染 | 已装（0.92 GB）；headless 实测可用；但 Cycles CPU 1080p 16 spp 69.6 s/帧、EEVEE 1080p 9.16 s/帧、无 HIP/CUDA GPU 计算；2596 帧不可行；一次 3–5 张高质量静帧/结构参考或 480×270 previs 可行 | 用 Blender 当主渲染器（时间不可接受）；完全不用（若需真实 3D 质感会缺手） | CPU 渲染占满 4 核/内存；渲染时禁并行；脚本 `-b -P` 可自动 | 3 张 3D 参考静帧在预算内产出并被用作 2.5D 分层素材；不承诺长片 Blender 渲染 |
| 9 | 是否需要本地视觉模型 | **不需要**；用现有网关的视觉模型（83/126 支持 image 输入，当前模型已实测读图） | 本机 RAM 5.89 GB（可用 0.9–1.4 GB）、iGPU 2 GB、无 CUDA/ROCm；无 Ollama/llama.cpp；下载/常驻模型会拖垮渲染与内存；网关已能看图 | 本地 VLM（硬件不够）；付费云 API（用户未授权付费，不采用） | 依赖现有网关额度/计费未知 → 批量基准前须用户确认；不额外花钱 | Reviewer 能对联系表+关键帧给出带证据的问题；VLM 与人工分歧受控（≤10 分） |
| 10 | 怎样让 Agent 自己查看与审查动画 | **“抽帧可见化 + 机器指标 + 独立 VLM 评审 + 人工终验”**：`capture_frames`/`contact_sheet`→`read` 图片附件；`frame_metrics`/`layout_check`/`tts/OCR`/`ffprobe` 量化；`generate_review_packet` 汇总；隔离 Reviewer 按 rubric 出报告；不能看视频/听音频的项显式列“需人工” | Pi 的 `read` 可附图片且当前模型有 image 输入（本轮实测）；Chrome+FFmpeg 全在；本机不能原生播放/聆听 | 只靠人看（不可扩展）；只靠模型看（幻觉/无量化）；只靠像素 diff（看不出单调/表意） | 每帧图片 token 成本→缩略图 960×540/联系表；渲染时不做评审 | A 轨全通过+ B 轨报告带帧号/指标证据+ C 轨人工确认；植缺陷召回 ≥8/10 |
| 11 | 如何防止反复套用同一低水平模板 | **机制四件套**：① 每个任务强制 ≥2 个概念级方向+样帧（GATE1）；② 视觉指纹（重心/覆盖率/对称/色数/入场直方图/镜头类型）跨镜与跨任务入库，对比阈值；③ 反套路清单（淡入依赖、中轴信息图、暗底霓虹、满屏粒子、只推镜）写进 knowledge+rubric；④ 基准反重复测试 R1–R9 红线 + Reviewer 必答“能否预测下一镜” | 审计显示 13 镜同版式/重心全居中/95 次淡入不是靠提醒能改的；必须用结构性门禁+可量化指纹+跨任务红线 | 只靠“写一条不要重复的规则”（无效）；随机强制风格（不可控/不科学） | 指纹脚本与打标需维护；阈值首轮校准 | 新 7 题首轮 R1–R9 不失败；后续轮次指纹冲突下降；人工盲看联系表可区分题与镜 |
| 12 | 如何从失败提炼通用经验 | **快慢双循环**：每次评审后写候选（≤5 条，带帧/指标/问题类）到项目 `lessons-candidates.md`；仅在**第二个独立任务复现**或官方来源确证后晋升到 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\`（active）；加入 `expires_on_model_change` 标记，模型升级重跑基准验证；无效→deprecated（不删）；跨项目稳定偏好经 `memory_add`（需用户认可） | 单次失败可能偶发；规则绑定旧模型会过时（LangChain Bitter Lesson）；防止知识库膨胀成噪声 | 每次评审直接改技能/知识（抖动、互相矛盾）；不做提炼（永远修单点） | 维护会话每 1–2 周审 pending；需要基准对比证据 | 每条 active 有来源与验证任务；目标问题类复发率下降；pending ≤10；deprecated 有记录 |
| 13 | 七项基准如何实施 | 按 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`：先跑**基线轮**（现有 3 技能，不改工具），再“+工具/知识/技能 v1”同题重跑；每题强制交付方向×2/设计说明/分镜/animatic/成片/自审/独立评审/修改记录；100 分 7 维+反重复 R1–R9+QA 植入缺陷≥8/10；首轮人工抽查全 7 题联系表，之后 2 题随机+所有 FAIL | 没有对照就无法证明提升；没有隔离评审就会自嗨 | 只跑 1 题（不测多样性）；只由作者评分（无效） | 每轮 7 题 × 2 方向：约 2–4 个工作日 + 网关调用；批量前确认额度 | 分数表 + 反重复判定 + 人工签字 + 与基线差值；不达标不得解冻正式制作 |
| 14 | 什么条件可重新启动正式动画制作 | 同时满足：① 基准 7 题平均 ≥80 且任一题 ≥65、无 blocker、反重复 R1–R9 全过；② QA 元测试 ≥8/10；③ 人工终验认可（7 题联系表 + ≥2 题全片）；④ 新工作区工具/技能/知识 v1 已提交并打 tag；⑤ 用户明确批准解冻 | 用外部可核验门槛替代“感觉可以了”；正式项目曾因缺少导演/审片能力只能产出模板化片子 | 不设门槛（重蹈覆辙）；过度苛刻（永远不动） | 未达标则继续建设/回归；正式项目保持冻结无损失 | 门禁报告 + 用户签字；达标后新项目在新工作区开，不修改既有 `vanadium` 已发布资产 |
| 15 | 哪些现在建设、哪些暂缓 | **现在（P0–P2，经批准后）**：工作区脚手架、确定性 QA 工具包、review packet/独立 Reviewer 协议、植入缺陷集、知识库骨架+种子条目、4 个新技能+1 升级、7 题 brief 定稿、基线+对照两轮基准（至少先 2 题试点）。**暂缓（P3+/按需）**：three.js、Motion Canvas 对照、Remotion/GSAP/anime/manim/lottie、本地 VLM、图像/视频生成、Blender 3D 动画、多 Agent 并发、30–50 案例全量（先 10–15）、DaaS/持续调度 | 先补最致命的“看不到/审不出/套路化”，再谈引擎升级；避免安装狂潮；每项暂缓都有“何时重新评估”的触发条件 | 一上来做全栈（工期爆炸、RAM/disk 压力、维护负担）；啥都不加（能力仍卡 L1） | P0–P2 预计 3–6 工作日；P3 1–2 周；磁盘 <1 GB（不含临时帧） | 每阶段验收表；暂缓项在 roadmap 有触发条件与重评节点 |

---

## 2. 软件与工具安装计划

**结论：P0–P2 不需要安装任何需要管理员权限的软件，不下载大模型，不新开付费服务。** 唯一将新增的依赖是未来工作区内局部 `npm i playwright-core`（与已用版本一致）与可选 `three`——均在工作区、无需管理员、卸载即回滚。

| 分类 | 工具 | 官方来源 | 版本 | 适配本机理由 | 安装方式 | 管理员? | GPU? | 磁盘/运行资源 | 许可/成本 | 回滚 |
|---|---|---|---|---|---|---|---|---|---|---|
| **必须安装** | （无新软件；现有 Node 26.13.1 / Python 3.13.17 / FFmpeg 9.1 / Chrome 159 / Pillow/numpy/scipy / Tesseract / Git 已满足 P0–P2） | — | — | 审计确认现有工具已足够 | — | — | — | — | — | — |
| **推荐安装（P1）** | `playwright-core`（仅工作区局部） | npm / Microsoft（`https://playwright.dev`） | `1.66.1`（与 vanadium 实测版本一致） | 驱动系统 Chrome 159 逐帧截图；不下载浏览器（`channel: 'chrome'`） | 在 `animation-lab` 下 `npm init -y` 后 `npm i -D playwright-core@1.66.1`（仅工作区 `node_modules` 14 MB） | 否 | 否（用系统 GPU 渲染） | ≈14 MB 磁盘；运行 1 Chrome 实例 0.5–1 GB 内存 | Apache-2.0；免费 | `rm -rf node_modules package-lock.json` 或 git checkout；不影响系统 |
| **推荐（需用户批准，P2）** | Pi `subagent` 扩展（官方示例，本地拷贝） | Pi 安装目录 `…\pi-coding-agent\examples\extensions\subagent\` | Pi 1.11.0 随附 | 给独立 Reviewer 真正隔离上下文；不联网 | 复制到 `C:\Users\ChangGuanDaoRen\.pi\agent\extensions\subagent\`（`index.ts`/`agents.ts`），新建 `~/.pi/agent/agents\visual-reviewer.md`；`/reload` | 否 | 否 | <1 MB；每次子任务一次模型调用 | Pi 附带示例；免费 | 删除该扩展目录与 agent md，`/reload` |
| **可选（P3，按触发条件）** | `three` | npm / threejs.org（GitHub mrdoob/three.js） | `0.188.0`（MIT；活跃） | 真正需要 3D/2.5D 光照/相机时；Chrome WebGL2 已实测可用 | 工作区局部 `npm i three@0.188.0`（用单文件 ESM 或打包 vendor） | 否 | 是（WebGL2；本机 iGPU 低-中性能） | ≈30–70 MB node_modules；渲染 1 Chrome + 中等 GPU | MIT；免费 | 移除依赖与试验分支；不影响正式栈 |
| **可选试验（P3）** | `@motion-canvas/core`/`2d`/`ui`/`vite-plugin`/`ffmpeg`/`create` | npm / motioncanvas.io（GitHub motion-canvas/motion-canvas） | `3.17.2`（MIT） | 仅在单独 experiment 里对照一次；其官方渲染从编辑器 UI 导出图片序列→FFmpeg | 独立目录 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\experiments\motion-canvas` 局部 `npm i` + `npm create @motion-canvas`；不改主工作区 scripts | 否 | 否 | 约 100–250 MB；TS/Vite 构建 | MIT；免费 | 整个 experiments 目录删除即可 |
| **可选（数据专项）** | `d3` / `vega-lite` | d3js.org / vega.github.io（GitHub） | 7.9.2（ISC）/ 6.5.0（BSD-3） | 仅当 T5/真实数据图表需要声明式规范时 | 工作区局部 npm/pip 或直接在 HTML 内联 | 否 | 否 | 几 MB | 免费 | 移除依赖 |
| **暂不安装** | Remotion（4.0.551，自定义许可：个人/小公司免费，大公司需许可） | remotion.dev | 4.0.551 | 需要 React 组件式视频与官方 CLI；当前现有管线已够；依赖重；许可非 OSI | 不装 | — | — | 数百 MB node_modules | 免费/受限条款 | — |
| **暂不安装** | GSAP（3.15.1，标准 no-charge 许可） | gsap.com | 3.15.1 | 有状态时间线与帧确定性冲突；许可非开源有使用限制 | 不装 | — | — | — | 免费/受限 | — |
| **暂不安装** | anime.js / lottie-web / pixelmatch / odiff-bin / @playwright/test | npm | 5.1.0/5.13.0/8.0.0/4.5.1 | 现有自写/numpy 方案足够；不增支线依赖 | 不装 | — | — | — | 免费 | — |
| **暂不安装** | Manim Community（0.22.1） | docs.manim.community | 0.22.1 | Windows cairo/pango 依赖链与 Python 3.13 组合风险；仅公式动画可能有优势；先不碰 | 不装（P3 若触发再评估；pip --user 仍可能失败） | 否（但需系统库） | 否 | 数十–数百 MB | MIT；免费 | 卸载包 |
| **暂不安装** | 本地 LLM/VLM（Ollama/llama.cpp + 模型） | — | — | RAM/GPU 不足（见 inventory） | 不装 | 否 | 否 | 需 GB 级内存/磁盘（不能） | 模型许可证各异 | — |
| **不引入** | 图像/视频生成 API、Docker 容器引擎、Adobe/After Effects、ML 训练框架 | — | — | 成本/可控性/本机硬件（Docker Win 容器无 compose/需重启；生成模型未授权付费） | 不执行 | — | — | — | — | — |

> 版本锁定原则：工作区 `package.json`/`requirements.txt` 固定次版本；升级前跑基准回归；官方来源与许可随依赖写入工作区 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\dependencies.md`。

---

## 3. 工作区目录结构（P0 创建；现阶段不创建）

```text
C:\Users\ChangGuanDaoRen\Desktop\animation-lab\
├── README.md  AGENTS.md  .gitignore           # 运行纪律/目录约定；temp、runs大文件忽略
├── agents\visual-reviewer.md                  # 评审子 Agent 角色（只读/证据要求）[需批准]
├── skills\                                     # 技能草稿（正式源仍在 C:\tools\agent-skills）
├── knowledge\                                  # INDEX.md + 01…10 域 + pending/ + deprecated 标记
├── references\                                 # cases/INDEX.md + 10–15→30–50 案例拆解；sources.md
├── tools\                                      # 确定性工具（Python/Node；所有输出带 JSON 摘要）
├── engines\                                    # 默认引擎=Canvas 2D 纯函数 HTML 收口/模板
├── assets\                                     # 可复用图元/配色/纹理/组件（经基准验证）
├── templates\                                  # 起手 HTML、storyboard schema、评审/报告模板
├── workflows\                                  # 阶段工件模板（brief/directions/style-spec/…）
├── benchmarks\
│   ├── tasks\T1..T7\brief.md + fixtures\
│   ├── runs\<run-id>\…                         # 帧/成片/日志（gitignore；仅留 meta.json/联系表缩略图）
│   └── scores\                                 # 各轮分数 JSON/MD（入库）
├── projects\                                   # 基准通过后新建的正式项目（各自子目录+AGENTS.md）
├── experiments\                                # motion-canvas/three.js 等一次性对照（结论入库，文件可删）
├── reports\                                    # 工具/评审/门禁报告
├── docs\                                       # dependencies.md、operations.md、changelog
└── temp\                                       # 帧序列/中间产物（gitignore；配额+清理）
```

- 研究文档：保留在 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\`；P0 在工作区 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\research\` 放本套文档副本或软引用，**修改原件前先抄到工作区**（避免两处漂移）。
- 现有 `vanadium-frontier-animation`：不复制大资产、不改源码；仅作为“参考实现/测试语料”只读使用。

---

## 4. 分阶段实施步骤（P0–P4）

> 工作量按 1 名熟练 Agent + 用户少量审批估算；模型调用成本仅现有网关。

### P0 — 工作区与基线准备（0.5 天；无模型/安装成本）

| 项 | 内容 |
|---|---|
| 目标 | 建 `animation-lab` 空壳、目录、git、规则、依赖清单、确认工具路径 |
| 前置 | 用户批准创建新目录 + 局部 npm 安装（推荐项） |
| 任务 | ① `mkdir animation-lab` + `git init` + README/AGENTS/.gitignore（temp、benchmarks/runs、node_modules、*.mp4 等）；② `npm init -y && npm i -D playwright-core@1.66.1`；③ 验证 Chrome headless 能打开本机 HTML 并截图；④ 写 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\dependencies.md`（版本/来源/许可）；⑤ 把研究文档副本放入 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\research\`；⑥ 建 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\tasks\T1..T7` 占位（brief 在 P2 定稿） |
| 文件 | `README.md`、`AGENTS.md`、`.gitignore`、`package.json`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\dependencies.md` |
| 命令 | `cd C:\Users\ChangGuanDaoRen\Desktop\animation-lab; git init; npm init -y; npm i -D playwright-core@1.66.1; node -e "…"`（截图测试） |
| 预期 | 工作区可截 1 张 1080p 图 + git 首次提交；无系统改动 |
| 验收 | ① `git status` 干净；② 截图 1920×1080 成功；③ 无全局安装/环境变量改动；④ 正式项目 `git status --short` 仍仅 `PROMPT-for-gpt.txt` |
| 失败处理 | npm 装不上 → 检查 `NO_PROXY=*`、npm registry 可达；改用复制 vanadium 的 `node_modules\playwright-core` 临时副本（记录差异） |
| 回滚 | 删除 `animation-lab` 目录即可（不涉及系统） |
| 资源 | 磁盘 ≈ 30 MB；CPU 低；需用户批准 |

### P1 — 视觉 QA 工具包 + 评审协议 + 植入缺陷集（2–3 天；模型成本少量）

| 项 | 内容 |
|---|---|
| 目标 | 把“能看见、能度量、能审片”做成可重复工具与流程 |
| 前置 | P0 完成；仅需本地工具（Chrome/FFmpeg/Python/Tesseract 已装） |
| 任务 | ① 抽 `vanadium` 的 `layout-check` 模式 → `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\layout_check.mjs`；② `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\capture_frames.mjs`（HTML→关键帧/序列 + 联系表原图）；③ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\contact_sheet.py`（2 fps 标注时间/镜号）；④ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\frame_metrics.py`（覆盖率/重心/对称/色数/直方图/入场分类代理）；⑤ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\video_probe.py`（规格/色彩四标签/AAC/faststart/帧数）；⑥ `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\generate_review_packet.py`（A 轨结果 + 联系表 + 关键帧 + storyboard 摘要 → packet）；⑦ 写 Reviewer prompt 与报告模板（在 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\templates\`）；⑧ 建 10 项植入缺陷样本（`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\qa-seeded\`）：缺字/重叠/出画/错字/失衡构图/三连镜重复/1 帧闪烁/旁白画面矛盾/时间错位/伪阴影；⑨ 用现有 `vanadium` 只读生成基线联系表/指标，验证工具在真实项目可用（不写回项目） |
| 文件 | `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\*.{py,mjs}`、`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\templates\review-*.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\qa-seeded\*`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\operations.md` |
| 命令（示例） | `node tools\capture_frames.mjs <html> --out temp\frames --frames 0,60,...`；`python tools\contact_sheet.py temp\frames --fps 2 --out reports\contact.jpg`；`python tools\frame_metrics.py …`；`python tools\video_probe.py <mp4>` |
| 预期 | 一个 `vanadium` 样片 30 秒内出联系表+指标；植入缺陷被测出 ≥8/10（先由脚本+人工验证；VLM 校准在 P2） |
| 验收 | ① A 轨检查在已知好片 0 误报（`vanadium` 全片 A1/A2/A8/A9/A10 通过）；② 植入缺陷机器能抓的项全抓（文字/闪烁/出格等）；③ Reviewer 用 packet 能复述“每镜头在干什么”并给出带证据问题 |
| 失败处理 | 某检查误报高 → 调阈值并记入 knowledge（不删检查）；Tesseract 不稳 → 降级为辅助证据，不当唯一判据 |
| 回滚 | git revert 该阶段提交；不影响其它目录 |
| 资源 | 磁盘 <100 MB + temp；CPU 低；模型少量（评审试点 2–3 次） |

### P2 — 知识库 v1、技能 v1、评审隔离试点、基准题定稿（3–5 天；需用户批准子 Agent 扩展）

| 项 | 内容 |
|---|---|
| 目标 | 把调研知识变成可执行 Skills 与知识条目；跑通隔离 Reviewer；定稿 7 题 brief；做 2 题试点 |
| 前置 | P1 完成；用户批准：安装 subagent 示例扩展、选定 Reviewer 模型、网关额度确认、新增技能入 `C:\tools\agent-skills` |
| 任务 | ① 建 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\INDEX.md` + 10 域种子约 25–35 条（按 knowledge-map；标注来源/日期/level）；② 写 4 个新技能 + 升级 `animation-principles` 草稿（先写在 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\skills\`，经审批后再进 `C:\tools\agent-skills` 并同步到 `~/.pi/agent/skills`）；③ 装 `subagent` 扩展 + `~/.pi/agent/agents\visual-reviewer.md`（只读/证据要求）；④ 用植入缺陷集+`vanadium` 联系表校准 Reviewer（召回≥8/10，输出符合模板）；⑤ 7 题 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\tasks\T1..T7\brief.md` 定稿（含 fixtures：CSV/CSV→T5 等；音频/WAV 可在 T7 用免付费合成或字幕版本）；⑥ 写 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\scores\` meta 格式与汇总脚本；⑦ 试点 2 题（一题叙事类 T1 或 T7、一题技术类 T4 或 T6）走完整流程 |
| 文件 | `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\knowledge\**`、`skills\**`（草稿）、`agents\visual-reviewer.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\tasks\**`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\scores\pilot.json`、`reports\pilot\*` |
| 命令（示例） | `python tools\kb_check.py`；`node tools\contact_sheet...`；评审通过子 Agent/新会话 |
| 预期 | 知识库里每条都有来源；2 个试点任务完成全工件并通过/暴露问题；Reviewer 报告可复核 |
| 验收 | ① `kb_check` PASS；② Reviewer 召回 ≥8/10 且 0 无证据结论（抽 10 条）；③ 试点能看出方向/构图/动作与旧做法不同（人工看联系表）；④ 无 blocker 流程漏洞（若有，记入修复清单） |
| 失败处理 | 试点不过：不改低验收标准；记录主要失败类别，回 P1/P2 修工具或技能；若只在某模型上失败，换 Reviewer 模型验证 |
| 回滚 | 技能改动不生效可移除/还原资产仓库；子 Agent 扩展删除目录 `/reload`；工作区 git revert |
| 资源 | 磁盘 <500 MB；模型调用主要在这一阶段（预计 2 题×（生成+多轮评审））；需用户确认额度 |

### P3 — 7 题全套基准（基线 + 干预对照）+ 门禁判定（1–2 周；CPU/模型成本最大）

| 项 | 内容 |
|---|---|
| 目标 | 产出可对比的 7 题成绩、反重复红线结果、门禁结论/解冻建议 |
| 前置 | P2 通过；用户确认运行模型/额度和 2 个 Reviewer 模型（若用双评） |
| 任务 | ① **基线轮**：临时关闭新增技能/不引用新知识（仅现有 3 技能+工具），跑 7 题；② **干预轮**：启用 Skills v1 + knowledge + QA 工具，跑 7 题（同模型/同题）；③ 两轮都跑反重复 R1–R9 与 QA 植入缺陷校准；④ 人工抽查：两轮各看联系表（首轮全 7 题），抽查至少 2 题全片；⑤ 汇总分数表/差值/问题类频次；⑥ 按阈值判定：通过→给解冻建议；未过→列修复项（更新 skills/knowledge 后回 P3 子集复跑）；⑦ 可选 P3 小试验（仅当门禁通过后且题预算有余）：Motion Canvas 单题对照、three.js 小样、Blender 参考静帧 |
| 验收 | ① 7 题×2 轮完整工件 + 分数表；② 门禁报告（avg/min/反重复/QA/人工）；③ 每轮自评 vs 评审的偏差统计；④ 所有原始评审路径可追溯 |
| 失败处理 | 若基线已很高（>阈值）→ 说明基准太易，需加难或改评分锚点（记录版本变）；若干预无提升 → 停止建新技能，定位哪个工具/规则没生效；若成本超预算 → 减 Reviewer 双评/减少重跑，不降低验收 |
| 回滚 | 不通过继续冻结正式项目；工件保留 |
| 资源 | 2×7 题 × 2 方向样帧+分镜+animatic+成片；渲染每次≤5 分钟（总渲染约 18×≤5=≤90 分钟 CPU 上限）；模型调用（需用户确认额度）；磁盘 > 几 GB（temp 清理+不入库） |

### P4 — 持续进化与可选引擎升级（门禁通过后，按轮次）

| 项 | 内容 |
|---|---|
| 目标 | 把一次提升变成长期机制 |
| 任务 | ① 每完成一个真实项目/基准轮：评审→候选 lessons→检查 2 次复现→晋级/淘汰；② 维护会话更新 knowledge/skills/INDEX 并跑受影响基准子集；③ 模型/工具升级：重跑 7 题，删过期规则；④ 触发式引入（见 §5 触发条件）：three.js/Motion Canvas/Manim/Blender 静帧/数据 DSL；⑤ 案例库从 10–15 补到 30–50；⑥ 每季度看一次许可/版本与安全（npm/pip 固定版本升级）；⑦ 新项目开发时用 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<name>` + 阶段门禁 |
| 验收 | 每轮有记录、有分数/问题与上一轮对比；没有“只新增文档无行为变化”的建设项 |
| 资源 | 持续少量；正式项目量级决定 |

---

## 5. 成本、依赖与触发条件

### 5.1 成本汇总

| 项目 | P0 | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|
| 软件/订阅 | 0 元 | 0 | 0 | 0 | 0 |
| 一次性安装 | 0（仅工作区 npm 14 MB） | 0 | 0（subagent 是本地示例拷贝） | 可选：three/Motion Canvas 数十–250 MB | 按触发 |
| API/模型 | 0（不调用） | 少量（评审试点） | 中（2 题全流程×评审） | **最大**（2×7 题多轮生成/评审；预估计费须用户确认网关口径） | 小–中 |
| 本地计算 | 可忽略 | CPU 分钟级 | 1–2 小时 CPU | 渲染≤几小时 CPU（分批）+ 内存单任务 | 持续 |
| 磁盘 | ≈30 MB | <150 MB | <700 MB | 1–5 GB（temp 帧序列可清；runs 不入库） | 按项目 |
| 维护 | — | — | 每次改技能同步/测试 | 每轮基准 | 每 1–2 周知识维护（0.5–1 h） |

**不产生**：任何付费账号、云服务、显卡、模型训练费用。

### 5.2 可选工具的“触发条件”（不到条件不装）

| 工具 | 触发条件 | 首先做的验证 |
|---|---|---|
| three.js | 基准/真实任务需要真实 3D 透视/遮挡/旋转/光照，且 Canvas 2.5D 明显不够 | 1 题对照 + 本机 Chrome WebGL2 帧时间测量 |
| Motion Canvas | 团队需要实时可视化编辑/TS 场景协作，或 P3 想要新范式对照 | 独立 experiment 只做 1 题 |
| Remotion | 需要 React 组件化生态/现成渲染服务且接受其许可条款 | 许可复核 + 依赖体积/渲染速度实测 |
| Manim | 数学公式/LaTeX 推导是主要内容且现有 Canvas 公式排版不够 | 先验证 pip 安装依赖链成功 |
| D3/Vega-Lite | 数据可视化成为主要题材、需要规范可复现图表 | 在 T5 做 A/B |
| Blender 完整 3D | 需要真实材质/光照的 3D 结构并愿意等 CPU 渲染或转远程渲染 | 3 张静帧预算验证；长片另行评估（本机不做） |
| 本地 VLM | 内存升级（≥16 GB）或获得小模型实测可用证据 | 小模型推理延迟/质量对比网关 |
| 图像/视频生成 | 用户明确批准预算/服务，且用途限于非交付参考（情绪板/草图） | 可控性/版权/成本评估 |

---

## 6. 主要风险与应对

| 风险 | 概率/影响 | 应对 |
|---|---|---|
| 模型评审迎合/幻觉 | 高/高 | Reviewer 隔离；必须证据/帧号；植入缺陷校准≥8/10；人工抽查；分歧>10 分以人工为准 |
| 基准跑完没有提升 | 中/高 | 先试点 2 题再全量；把技能/规则与问题类绑定；无提升就停/回滚某规则，而不是加更多文档 |
| 上下文/成本超支 | 中/中 | packet 只给缩略图/指标；评审用短 rubric；每 run 计量；批量前用户确认额度 |
| 本机内存耗尽 | 中/中 | 串行渲染；一次只开 1 Chrome；不装常驻模型；批处理缩小图 |
| 数据/科学错误 | 中/高 | 内容分析带证据；科学可视化技能；Reviewer 检查事实/边界；人工终验 |
| 规则刚性化/套路化 | 中/中 | pending 两次验证才生效；deprecated；反重复指纹；模型升级重跑 |
| 目录/权限混乱 | 低/中 | 只写工作区；不碰 `~/.pi` 除非批准；技能统一资产仓库；git 小步提交 |
| 依赖/许可变化 | 低/中 | 固定版本；依赖清单含许可；Cloud/付费不启用 |

---

## 7. 需要用户批准的事项（进入执行前一次性确认）

1. **创建工作区**：新建 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`（git 仓库）并从 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\` 复制研究文档种子。
2. **局部依赖**：在 `animation-lab` 本地 `npm i -D playwright-core@1.66.1`（14 MB，无管理员，无全局改动）。
3. **子 Agent 扩展**：把 Pi 自带示例 `subagent` 复制到 `~/.pi/agent/extensions/subagent/`，并新增 `~/.pi/agent/agents\visual-reviewer.md`；需 `/reload`。若暂不批准：Reviewer 由人新开 pi 会话/人工执行，不影响 P0/P1。
4. **模型/额度**：P2–P3 使用现有 `ai-gateway-hub` 模型；请确认可用额度/计费口径（尤其 7 题×2 轮基准）；选定 Reviewer 模型（可先与主模型不同；不新增付费 API）。
5. **技能资产改动**（P2 末）：把 4 个新技能与 1 个升级写入 `C:\tools\agent-skills`（唯一源）并同步到 `~/.pi/agent/skills`；届时再发一次清单。
6. **不做的事（默认）**：不购买任何服务/积分；不修改 `vanadium-frontier-animation` 任何文件；不装全局软件；不开放端口；不改系统配置/代理；不把研究内容写入长期记忆（除非你确认要记）。

---

## 8. 本方案成功的总验收标准

1. **工具真实可用**：P1 工具对 `vanadium` 现有成片可重复产出联系表/指标/探针；对 10 项植入缺陷机器+VLM 检出一致性 ≥8/10。
2. **评审真实独立**：Reviewer 隔离上下文、报告无无证据结论、给出分数/问题/证据；与人工分歧统计公开。
3. **能力提升可证明**：7 题两轮对照（同模型、同题、同工件要求）显示总分提升 ≥8 分 或 ≥2 个维度 ≥权重 10% 分差，且反重复红线通过、无新增 blocker、人工抽查认可；否则结论写“未证明提升”。
4. **知识/技能有行为效果**：每条 active 规则有验证来源与过期标记；基准目标问题类下降；pending 不超 10；无“只写文档”的交付。
5. **门禁可执行**：达标（avg ≥80、min ≥65、反重复通过、QA≥8/10、人工认可）才解冻正式动画制作；否则保持冻结并回 P1–P3 子集修复。
6. **边界保持**：正式 `vanadium` 项目与已发布 v1.0.2 资产未改动（检查 git 与哈希）；无付费、无未授权安装、无凭据入库。
