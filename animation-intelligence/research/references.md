# 研究来源清单（References）

- 访问/核实日期：2026-12-24（+08:00）
- 说明：**类型**=官方文档 / 官方仓库 / 官方博客 / 标准组织/百科 / npm registry / 本机实测；**可信度**=高（一手官方/本机实测）/ 中（社区/二手，仅参考）。
- 不写未实际打开或仅凭记忆的条目；链接可访问性在本机受 TUN/代理影响（个别站点首次 000，重试 200），已按成功读取记录。
- 来源使用原则：事实以官方/实测为准；推断在正文标 **[推断]**；不把宣传材料当实测。

## 1. Pi Agent 官方文档（本地安装，1.11.0）

| 名称 | 位置/URL | 类型 | 用于 | 可信度 |
|---|---|---|---|---|
| Pi Skills 文档 | `C:\Users\ChangGuanDaoRen\.pi\agent\install\releases\1.11.0\node_modules\@earendil-works\pi-coding-agent\docs\skills.md`（官方仓库 `https://github.com/earendil-works/pi-coding-agent`） | 官方文档 | 技能发现/按需加载/SKILL.md 规范/`/skill:`/Agent Skills 规范 | 高 |
| Pi Extensions 文档 | 同目录 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\extensions.md` | 官方文档 | 扩展机制、示例目录清单、`subagent/` 示例（registerTool/exec） | 高 |
| Pi subagent 示例 | 同目录 `examples\extensions\subagent\README.md`、`index.ts`、`agents.ts` | 官方示例源码/说明 | 子 Agent 独立上下文/单/并行/链式/安装方式（复制到 `~/.pi/agent/extensions/subagent` + agents） | 高 |
| Pi codemode 文档 | 同目录 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\codemode.md` | 官方文档 | 并行工具调用/`models`/输出上限/沙箱限制 | 高 |
| Pi how-pi-works / compaction 文档 | 同目录 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\how-pi-works.md` 等 | 官方文档 | 上下文/会话机制 | 高 |

## 2. 本机说明与实测（本机事实）

| 名称 | 位置/命令 | 类型 | 用于 | 可信度 |
|---|---|---|---|---|
| 机器速查 core.md | `C:\tools\machine-facts\references\core.md`（2026-12-17 复核） | 本机台账 | 目录约定、运行时、端口、账号/权限 | 高（配合本轮实测） |
| 本机工具 tools.md | `C:\tools\machine-facts\references\tools.md` | 本机台账 | Scoop/npm/pip 约定、Blender MCP、Pi 1.11.0 改动、Codex 等 | 高 |
| 本机坑 pitfalls.md | `C:\tools\machine-facts\references\pitfalls.md` | 本机台账 | 编码/代理/Windows 坑、PowerShell UTF-8 BOM、npm 11 allow-scripts | 高 |
| 项目清单 projects.md | `C:\tools\machine-facts\references\projects.md` | 本机台账 | 桌面项目、`C:\central\projects` 用途 | 高 |
| 本轮硬件/软件探针 | 命令与读数见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\local-environment-inventory.md` §1–§3 | 本机实测 | CPU/内存/GPU/磁盘/OS/Chrome/FFmpeg/Blender/WebGL2/OCR | 高 |
| Blender 性能探针 | `C:\central\temp\ai-research\blender_probe.py`、`gpu_probe.py`、`blender\` 输出 | 本机实测 | Cycles CPU 1080p 16spp 69.59 s/帧；EEVEE 1080p 9.16 s/帧；HIP 失败；compute devices 仅 CPU | 高 |
| FFmpeg AMF vs x264 探针 | `C:\central\temp\ai-research\amf.mp4`、`x264.mp4` | 本机实测 | 1.93 s/4432209 B vs 2.01 s/2358700 B（同 60 帧 1080p 源） | 高（非严格质量对比） |
| WebGL 探针 | `C:\central\temp\ai-research\webgl_probe.cjs` | 本机实测 | Chrome 159 headless WebGL2 / ANGLE AMD D3D11 / MAX_TEXTURE 16384 / 200 次 clear 2 ms | 高 |
| 现有项目审计指标 | `C:\central\temp\ai-research\frame-metrics\frame-composition-metrics.json`、`frames1s\`、`contact-sheet-2fps.jpg` | 本机实测（对只读项目） | 覆盖率/重心/对称/色数/1 fps 差分/13 镜版式判断 | 高 |

## 3. 官方技术文档（外部）

| 名称 | URL | 类型 | 用于 | 可信度 |
|---|---|---|---|---|
| Motion Canvas 文档：Introduction | `https://motioncanvas.io/docs/`（2026-12-24 读取；另存 `C:\central\temp\ai-research\d16a913f.html`） | 官方文档 | TS generator 库+编辑器实时预览；面向信息型矢量动画并与旁白同步；非传统视频剪辑替代品；MIT | 高 |
| Motion Canvas 文档：Rendering | `https://motioncanvas.io/docs/rendering/`（另存 `49472d11.html`） | 官方文档 | 编辑器 Video Settings/Frame rate/Scale/Color Space/File Type/Render→/output 图片序列→FFmpeg；Snapshot | 高 |
| Motion Canvas 仓库 | `https://github.com/motion-canvas/motion-canvas`（GitHub API 2026-12-24：21,601★, pushed_at 2026-07-02, default main, MIT per LICENSE 读取） | 官方仓库 | 活跃度、许可证、issue 数（181） | 高 |
| Motion Canvas npm 包 | npm `@motion-canvas/core @2d @ui @vite-plugin @ffmpeg @create @player`（`npm view`：3.17.2，MIT，time.modified 2025-02-16；`npm search` 显示发布时间 2024-12-14；`@motion-canvas/cli` 查询无结果） | npm registry | 版本/许可/发布时间 | 高 |
| Remotion 文档：License and terms | `https://www.remotion.dev/docs/license` | 官方文档 | 许可/定价/FAQ 入口 | 高 |
| Remotion LICENSE.md | `https://raw.githubusercontent.com/remotion-dev/remotion/main/LICENSE.md`（2026-12-24 读取） | 官方仓库 | 自定义 Remotion License：个人/小公司免费（含商业）；达到规模公司需公司许可；非 OSI | 高 |
| Remotion 仓库 / npm | `https://github.com/remotion-dev/remotion`（81,264★, pushed 2026-12-24）；npm `remotion@4.0.551`, `@remotion/cli@4.0.551` | 官方仓库/npm | 活跃度/版本/许可标记 `SEE LICENSE IN LICENSE.md` | 高 |
| GSAP Standard License | `https://gsap.com/community/standard-license/`（另存 `gsap_lic.html`）与 `https://gsap.com/`（200） | 官方文档 | “Standard No Charge” license 条款与限制；非开源 | 高 |
| GSAP 仓库 / npm | `https://github.com/greensock/GSAP`（32,946★，pushed 2026-11-04）；npm `gsap@3.15.1`（Standard 'no charge' license） | 官方仓库/npm | 活跃度/许可/版本 | 高 |
| Three.js 仓库 / npm | `https://github.com/mrdoob/three.js`（122,499★, pushed 2026-12-24, MIT）；npm `three@0.188.0`（MIT） | 官方仓库/npm | 活跃度/版本/许可 | 高 |
| Three.js 文档站 | `https://threejs.org/`（HTTP 200）；`https://threejs.org/manual/` 正文提取仅得标题（未核到正文） | 官方站点 | 仅确认站点可达；**不引用未读到的具体 API/结论** | 高（可达性）/ n/a（内容） |
| Playwright Visual comparisons | `https://playwright.dev/docs/test-snapshots`（2026-12-24 读取，6,285 chars） | 官方文档 | `expect(page).toHaveScreenshot()`；首次生成 ref，后续比对；文档警告渲染随 OS/版本/硬件/电源等变化 | 高 |
| Playwright 仓库/npm | npm `playwright-core@1.66.1`（vanadium 本地实测）；Python `playwright` 可装 1.66.1（pip index 查询，未装） | npm/PyPI/本机 | 版本/可用性 | 高 |
| FFmpeg Filters 文档 | `https://ffmpeg.org/ffmpeg-filters.html`（2026-12-24 读取，897,369 chars） | 官方文档 | 滤镜索引（blackdetect/freezedetect/ssim/psnr/signalstats/tile/minterpolate/vidstabdetect 等）；本机 `ffmpeg -filters` 实测存在同名滤镜 | 高 |
| FFmpeg 官网/本机 | `https://ffmpeg.org/`（200）；本机 FFmpeg 9.1-full_build（gyan.dev） | 官方/本机 | 版本/编码器/硬件加速列表 | 高 |
| Blender CLI Arguments 手册 | `https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html`（Blender 5.3 Manual，16,259 chars 读取） | 官方文档 | `-b/--background`、`-a/--render-anim`、`-f`、`-s/-e/-j`、`-P` 等 | 高 |
| Blender 本机 | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --version`（5.3.0，build 2026-11-10） | 本机实测 | 版本/渲染实测 | 高 |
| Manim Community 文档 | `https://docs.manim.community/en/stable/`（2026-12-24 读取，6,191 chars） | 官方文档 | 程序化生成数学/技术动画；ManimCE 与 3b1b 原版分支关系；Python；pip 可装 0.22.1（未装） | 高 |
| D3 / Vega-Lite / Lottie / anime.js / pixelmatch / odiff npm | `npm view <pkg> version license time.modified`：d3 7.9.2 ISC（2026-11）；vega-lite 6.5.0 BSD-3（2026-10）；lottie-web 5.13.0 MIT（2025-05）；animejs 5.1.0 MIT（2026-12）；pixelmatch 8.0.0 ISC；odiff-bin 4.5.1 MIT | npm registry | 版本/许可/更新时间 | 高 |

## 4. 动画知识/原则来源

| 名称 | URL/位置 | 类型 | 用于 | 可信度 |
|---|---|---|---|---|
| Twelve basic principles of animation（Wikipedia，引 Ollie Johnston & Frank Thomas《The Illusion of Life》1981） | `https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation`（API 读取 `C:\central\temp\ai-research\wiki12.json`，12,132 字符；2026-12-24） | 百科（引权威教材） | 12 原则名称与定义；说明源于手绘、同样适用于计算机动画 | 中-高（原文来自维基引用，书中原文未逐字核；仅作概念引用） |
| 既有技能 `animation-principles`（SKILL.md + references） | `C:\Users\ChangGuanDaoRen\.pi\agent\skills\animation-principles\SKILL.md`、`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\references\{easing-curves.md,easing-graph-editor.md,twelve-principles.md}` | 本机既有资产 | 缓动曲线/时长/三分法/12 原则；被审计引用 | 高（本机资产） |
| 既有技能 `javascript-animation` | `C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\SKILL.md`、`scripts\{render.mjs,asset-audit.mjs,layout-check.mjs}`、`assets\starter.html` | 本机既有资产 | Canvas 单文件范式、自检流程、layout-check 语义（仅查文字碰撞/文字压 keep 框） | 高 |
| 既有技能 `explainer-video` | `C:\Users\ChangGuanDaoRen\.pi\agent\skills\explainer-video\SKILL.md` | 本机既有资产 | 解释片结构/节奏/观看检查；产品向而非科学向 | 高 |
| vanadium-frontier-animation 项目 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation`（HEAD `9b9aae2…`；`src\*.js`、`data\*.json`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\10`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\11`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\17`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\18`、`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\*`） | 本机只读案例 | 能力审计全部证据；`node tools\render-film.mjs` 约 5 分 05 秒（`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\11` L172）；13 镜相机数据（`data\storyboard.json`） | 高 |

## 5. LangChain Design Agent（架构参考）

| 名称 | URL | 类型 | 用于 | 可信度 |
|---|---|---|---|---|
| How We Built Our Design Agent（LangChain Blog，2026-10-27，Amal Irgashev / Shreya Talegaonkar，22 min） | `https://www.langchain.com/blog/design-agent`（原 `blog.langchain.com/design-agent/` 301 至此；2026-12-24 读取 26,120 字符） | 官方博客 | 关键经验：taste 来自上下文（designer principles + anti-slop + feedback reasoning）；给 Agent 一台“设计师电脑”（每线程沙箱）；**删除随模型升级过期的规则**（Bitter Lesson）；技能≈48 个/按任务域/可组合；Wiki 集中知识；门禁把可度量事写进代码；storyboard→animatic→production 由代码强制顺序；异步子 Agent 与主 Agent 协调（start_task/check_tasks/…）；快慢双循环记忆（≤5 条 evidence-backed lessons/作业；每周合并入 skills/wiki）；AGENTS 索引 ≤200 行；权重/成本（median 请求 ~$0.50 模型成本，早期 ~$8） | 高（官方自述经验；其成本/效果数字为对方自报，未独立复现） |
| langchain-ai/design-agent 仓库 | `https://github.com/langchain-ai/design-agent`（2026-12-24：847★、fork 125、created 2026-10-18、pushed 2026-12-23、Apache-2.0） | 官方开源仓库 | 开源 harness（Deep Agents + Managed Agents 部署、每线程沙箱 Chromium/ffmpeg/HyperFrames/motion-studio/异步子 Agent；技能与 wiki/gates/memory 结构） | 高 |
| design-agent docs/evals.md 与 README | `https://raw.githubusercontent.com/langchain-ai/design-agent/main/docs/evals.md`（2,426 chars）、`.../README.md`（20,832 chars） | 官方仓库文档 | Evals 设计：19 项 design set + behaviors（source-blind）；按交付文件/文案精确/无编造/artifact-contract 自动评分；每次 run 有预算分钟/美元上限并先问；README：品牌代码化、机器可数项（颜色/字体/对比度/尺寸/图表数学）每次渲染检查、taste 留给设计师 | 高 |
| HyperFrames / motion-studio 提及 | 同上博客（HyperFrames=HeyGen 开源视频框架，GSAP 时间线，web 页即视频；motion-studio=自建 canvas 引擎，每帧混合最多 16 时刻做运动模糊） | 官方博客描述 | 仅作方法论/技术方向参考；**未在本机验证/未引入** | 中（对方描述） |

## 6. 明确标注为未验证/推断的内容

| 内容 | 状态 |
|---|---|
| 本机未来安装 `three@0.188.0`/`@motion-canvas/*`/Remotion 的实际渲染速度与内存占用 | **未测**（未安装）；方案里只给试验条件与验收，不给性能承诺 |
| 本机运行 `playwright-core` 于新工作区的可行性（目前只在 vanadium 项目内实测） | **推断**（同 Node/Chrome，版本一致 → 应可行；P0 验证） |
| 网关 126 模型中 83 个 image input 的实际视觉质量/限流/计费 | **未测**（只读目录字段；本轮只用当前模型读图） |
| 基准测试中 Reviewer 与人工的一致性、7 题难度是否过高/过低 | **待 P1–P3 实测校准**（当前阈值是工程初值） |
| 用户对某一风格/题材的审美偏好 | 未读取个人长期记忆；本方案不假设偏好，方向由呈现给用户选择/基准评审判定 |
| 把“动画知识 + 多方向 + 审片”转为 7 题 ≥80 分的实际达成时间 | **推断**：P2–P3 约 2–3 周（若模型执行效率/额度正常）；以 P3 结果为准 |
