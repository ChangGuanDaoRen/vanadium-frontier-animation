# 本机环境盘点（Animation Intelligence 调研，第一阶段）

- 盘点时间：2026-12-24 19:24–19:45（+08:00）
- 盘点原则：全部来自本机实际命令读数；未安装、未修改任何软件、环境变量、注册表、代理或正式项目。
- 原始证据：命令输出见正文；中间产物在 `C:\central\temp\ai-research\`（可删）。
- 标注约定：**[实测]** = 本轮命令读数；**[官方]** = 官方文档/仓库；**[推断]** = 基于读数的判断。

---

## 1. 硬件清单 [实测]

| 项目 | 读数 | 证据命令 |
|---|---|---|
| 机型 | Dell Inc. Vostro 3405（笔记本） | `Win32_ComputerSystem` |
| 操作系统 | Windows 10 企业版 LTSC 2021，21H2，OS Version 10.0.19044，UBR 7943，64 位 | `Win32_OperatingSystem`、`HKLM\...\CurrentVersion` |
| CPU | AMD Ryzen 5 3500U with Radeon Vega Mobile Gfx；4 核 8 线程；标称 2.1 GHz；L3 4096 KB | `Win32_Processor` |
| 内存 | 可用总量 5.89 GB；观察时可用 0.94–1.40 GB；页面文件 C: 未用 11.22 GB（已分配 11494 MB） | `Win32_OperatingSystem`、`Win32_PageFileUsage` |
| 核显 | AMD Radeon(TM) Graphics（Vega，iGPU）；CIM AdapterRAM = 2,147,483,648 B（≈2 GB，共享内存口径）；驱动 31.0.21921.9006，日期 2025-03-12 | `Win32_VideoController` |
| 虚拟显示适配器 | OrayIddDriver Device（向日葵虚拟显示器，非计算用） | `Win32_VideoController` |
| 计算加速 | 无 NVIDIA；无 CUDA；无 ROCm/HIP（Blender 启动报 `HIPEW initialization failed`，compute devices 仅 CPU）；Vulkan 1.x DLL 存在，DirectML.dll 存在（版本较旧，2021-10-06） | Blender Cycles 探针、System32 文件列表 |
| 磁盘 | SK hynix BC511 NVMe 256 GB（238.5 GB）；C: 已用 189.3 GB，剩余 48.5 GB（80%） | `Win32_DiskDrive`、`df -h /c` |
| 显示 | 内屏/主屏 1920×1080，60 Hz，单显示器；物理型号字段为空 | `Win32_VideoController`、`Screen.AllScreens` |
| 电源方案 | 平衡（GUID 381b4222…） | `powercfg /getactivescheme` |
| 架构 | x64（AMD64） | `python -c sys.version` 等 |

### 与动画创作直接相关的硬件实测

| 测试 | 读数 | 结论 |
|---|---|---|
| Blender 5.3.0 `-b --factory-startup` Cycles CPU 1080p / 16 spp / 单帧（默认场景猴头+日光） | **69.59 s/帧** | 本机不适合用 Cycles 跑整段 3D 动画；只适合少量关键静帧 |
| Blender EEVEE 1080p 单帧（同上） | **9.16 s/帧** | 单帧可用；2596 帧按此速度约 6.6 小时（未计合成与波动），不可作为主渲染路径 |
| Blender Cycles CPU 480×270 / 8 spp | 3.29 s/帧（另含启动 5–10 s 初始化） | 低分辨率 previs 可接受 |
| Blender 后台可用引擎 | factory startup 下 `RenderSettings.engine` 枚举仅 `BLENDER_EEVEE`；`CYCLES` 可通过插件名直接使用；Workbench 枚举访问报 IndexError | 用 Blender 必须显式指定 CYCLES/EEVEE 并测试 |
| Headless Chrome（Playwright `channel: chrome`）WebGL2 | 可用：`ANGLE (AMD, AMD Radeon(TM) Graphics (0x000015D8) Direct3D11 vs_5_0 ps_5_0, D3D11)`，MAX_TEXTURE_SIZE 16384 | 浏览器 WebGL2 渲染可用；无需安装驱动 |
| 200 次 1080p 全屏 `gl.clear` @ WebGL2 | 2 ms（仅管道同步探针，不代表真实场景帧率） | 浏览器 GPU 路径工作正常 |
| FFmpeg 1080p 60 帧 H.264 编码：`h264_amf` 对比 `libx264 medium crf18` | AMF 1.93 s / 4.43 MB；x264 2.01 s / 2.36 MB（同一 2 秒 testsrc2 源） | AMF 硬件编码可用但体积约 1.9×；正式交付仍用 libx264，AMF 可作迭代预览候选 |
| 正式项目既有渲染速度 | `render-film.mjs` 全片 2596 帧约 **5 分 05 秒**（官方 M8 记录，本机同构流水线） | 浏览器逐帧截屏→FFmpeg 是当前最成熟的路径，约 0.12 s/帧 |
| Tesseract 5.5.3 `chi_sim` 1080p 单帧 OCR | 1.57 s / 3.58 s（两帧，`--psm 11`） | 可用于文字漏出/溢出辅助检查；不适合逐帧全量 |
| numpy/Pillow 13 帧构图指标 + 87 帧 1 fps 差分分析 | 数秒内完成 | 图像统计/视觉回归检查在本机完全可行 |

### 硬件对工作流的实际影响 [推断]

1. **浏览器逐帧渲染 + FFmpeg 是本机主力**：1080p30 的 30–90 秒成片约 3–8 分钟渲染完；代价是 Chrome 单实例约 0.5–1 GB 内存，渲染期间应单任务、不并行 Blender/大型应用。
2. **内存是首要瓶颈**：物理内存 5.89 GB、可用常只有 0.9–1.4 GB。任何“本地大模型常驻 + 浏览器 + 渲染”并行会触发换页；本地视觉/语言模型不现实（见 §5）。
3. **没有可用 GPU 计算栈**：iGPU 仅够 WebGL/WebCodecs/硬件编码；CUDA/ROCm 均无，DirectML 旧 DLL 不代表有可用模型加速；不要规划本地扩散模型、本地 VLM、GPU 路径追踪。
4. **Blender 定位**：已装 5.3.0（约 0.92 GB）；只适合离线生成单个 3D 静帧/参考图/低分辨率 previs，不适合 2596 帧级别正式渲染；视频编码与 2D 合成仍回浏览器/FFmpeg 路径。
5. **磁盘 48.5 GB 余量**：够本轮及后续实验（每 30 秒 1080p yuv420p 成片 10–20 MB、帧序列 PNG 约 1–3 GB/片）；但要设 `temp` 清理纪律，避免 benchmark 帧序列堆积。
6. **不是瓶颈的部分**：网络通（`api.github.com` 200，TUN fake-IP 198.18.x.x）；GitHub MCP 可用；npm registry 可查；Chrome 159 与 Node 26/Python 3.13/FFmpeg 9.1 版本都很新。

---

## 2. 软件清单 [实测]

### 2.1 运行时与 CLI

| 软件 | 版本/路径 | 状态 |
|---|---|---|
| Node.js | v26.13.1（Scoop `nodejs-lts`） | 可用 |
| npm | 11.20.0；pnpm 12.23.0 | 可用（全局包装在 `%APPDATA%\npm`） |
| Python | 3.13.17（`C:\Users\ChangGuanDaoRen\scoop\apps\python313\current\python.exe`），pip 26.3（用户站点） | 可用 |
| Git | 2.56.1.windows.1 | 可用 |
| FFmpeg / ffprobe | 9.1-full_build（gyan.dev）；编码器含 libx264、libx265、h264_amf、h264_nvenc/qsv;硬件加速列表含 cuda/vaapi/dxva2/qsv/d3d11va/opencl/vulkan/d3d12va/amf | 可用 |
| ImageMagick | 7.1.2-36 Q16-HDRI x64（Scoop） | 可用 |
| Tesseract | 5.5.3 + tesseract-languages 4.1.0（含 chi_sim） | 可用（OCR 1.5–3.6 s/帧） |
| Poppler | 26.09.0（pdftoppm 等） | 可用 |
| Pandoc | 3.14；MiKTeX 25.12（xelatex）；LibreOffice 26.8.3 | 可用（文档链路） |
| Blender | 5.3.0（`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`，≈0.92 GB）；后台 headless 实测 | 已安装且可运行；见 §1 性能限制 |
| 7-Zip / qpdf / jq / yq / ripgrep / fd / sqlite | 已装 | 可用 |
| Docker | CLI 29.10.2 已装；Windows 容器/WSL2 功能未生效 | 不可用（本机无 Linux 容器引擎） |
| gh | Scoop 已装，但当前 shell 未认证（`gh auth login` 提示）；GitHub 访问走 `mcp__github__*` | 部分可用（GitHub MCP 正常） |

### 2.2 浏览器与自动化

| 软件 | 版本/位置 | 状态 |
|---|---|---|
| Google Chrome | 159.0.8154.113（`C:\Program Files\Google\Chrome\Application`） | 可用；headless 实测 WebGL2 正常 |
| Microsoft Edge | 159.0.4402.78（`C:\Program Files (x86)\Microsoft\Edge\Application`） | 可用 |
| playwright-core | 1.66.1（仅存在于正式项目 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\node_modules`，14 MB） | 可用；**不是全局安装**，新工作区需要自带 `package.json` 局部安装 |
| @playwright/test / puppeteer | 未安装 | 缺失 |
| pixelmatch / odiff-bin | 未安装（npm 上 8.0.0 / 4.5.1 可查） | 缺失；可用 numpy/PIL 自写 diff 替代 |

### 2.3 Python 包

已装（用户站点）：numpy 2.5.5、Pillow 13.0.0、scipy 1.18.1、matplotlib 3.11.2、onnxruntime 1.32.0、requests 2.34.2 等。
未装：opencv-python（cv2）、torch、transformers、manim、playwright（Python 侧）、diffusers、openai 等。

### 2.4 Node 全局包

`@openai/codex@0.180.0`、`@upstash/context7-mcp@4.8.0`、`docx@9.17.0`、`eslint@10.15.0`、`pnpm@12.23.0`、`pptxgenjs@4.0.1`、`prettier@3.10.1`、`react@19.3.1`、`react-dom@19.3.1`、`react-icons@5.7.0`、`sharp@0.35.6`、`tsx@4.23.15`、`typescript@7.0.2`。
未装：motion-canvas 系列、remotion、gsap、three、animejs、lottie-web、d3、vega-lite、manim（npm 不存在，Python 包 0.22.1 可装）。

### 2.5 明确未安装 / 不可用

- Blender 之外无 Maya / Cinema 4D / Houdini / After Effects / Premiere / DaVinci Resolve。
- 无 Inkscape、无 Krita、无 GIMP（ImageMagick/浏览器可替代）。
- 无 Ollama、无 llama.cpp server、无 LM Studio、无 vLLM；`~/.ollama` 不存在；`ollama` 命令不存在。
- 本机手机侧有 ServLlama 1.2.2（iQOO 手机，经 `C:\tools\phone-llm`），当前未运行且不在本地工作流中（[机器台账](C:\tools\machine-facts\references\tools.md)），不作为本机算力。
- 无付费图像/视频生成 API 配置（不得擅自使用/购买）。

---

## 3. Agent 环境盘点 [实测 + 官方本地文档]

| 项目 | 读数 |
|---|---|
| Agent 框架 | Pi Coding Agent **1.11.0**（`C:\Users\ChangGuanDaoRen\.pi\agent\install\releases\1.11.0\node_modules\@earendil-works\pi-coding-agent`） |
| 当前模型 | `PI_PROVIDER=ai-gateway-hub`，`PI_MODEL=workbuddy/deepseek-v4.1-flash`，`PI_REASONING_LEVEL=max`（本会话环境变量） |
| 模型网关 | 本机 `ai-gateway-hub`（openai 兼容；网关端口见 `C:\tools\machine-facts\references\core.md`，8788/v1，属本地中转，不改配置） |
| 可用模型目录 | `models-store.json`：ai-gateway-hub **126** 个模型，其中 `input` 含 `image` 的 **83** 个；另有 deepseek 2（1 个含图）、google 24（24 个含图）、openai 42（42 个含图）。当前默认模型 `workbuddy/deepseek-v4.1-flash` 在 ai-gateway-hub 目录里标 `input: ["text","image"]` |
| **图片视觉输入** | **可用且本轮已实测**：`read` 工具读取 `still-0060.jpg`、`contact-sheet-2fps.jpg` 直接作为图片附件进入当前会话并被识读 |
| 音频/视频感知 | Pi 内置工具没有音频播放或视频理解接口；音频只能靠波形/时长等脚本指标或人工听检；视频只能抽帧为图片或人工播放 |
| 截图/浏览器 | `browser` MCP（受控调试浏览器，CDP 9225/9235；`mcp__browser__*` 工具）、Playwright（项目局部）、computer-use MCP（桌面操作）、`img.js`（/img 把图片塞入对话） |
| 其它 MCP（`mcp.json` 实测） | browser、context7、memory、machine、github、cloudflare、email、computer-use、search、mifblender（Blender MCP，需 Blender 运行 + 8792）、zotero |
| 已装扩展（`~/.pi/agent/extensions/` 生效项） | `guard.js`（高危拦截）、`memory.js`（长期记忆）、`img.js`、`moxing.js`、`rules.js`（规则注入）、`ai-gateway-hub.js` |
| 长期记忆 | `memory_*` 工具 + `C:\my\memory` 引擎；已有 `personal-memory` 技能；本轮只读未写 |
| 技能（全局 `~/.pi/agent/skills`，12 个） | agent-toolkit、animation-principles、blender、browser、computer-use、explainer-video、javascript-animation、machine-facts、office、personal-memory、proxy、zotero；技能目录同时有 `.agent-config-archive`（历史归档） |
| 技能机制（官方本地 docs/skills.md） | 启动时只把 name+description+path 放进系统提示；命中时模型再读 `SKILL.md`；可用 `/skill:<name>` 强制；支持 scripts/references/assets；修改需 `/reload` |
| 子 Agent 能力 | **当前未安装子 Agent 工具**。Pi 官方示例扩展 `examples/extensions/subagent/`（`index.ts`）提供：为每次子任务 spawn 独立 `pi` 进程、隔离上下文、支持 single/parallel/chain（最多 8 个任务/并发 4）。未复制到 `~/.pi/agent/extensions`，使用需用户批准安装 |
| codemode | 可用：QuickJS 沙箱内 `tools.<name>(args)` 并行/串联调用，仅输出返回给模型；含 `models`（非 LLM 模型/图像生成，需另行配置核实，本轮未调用） |
| 网络/代理 | 系统代理 PAC（127.0.0.1:8767），出口 17890；`api.github.com` 200（约 1.9 s）；npm registry 可查；motioncanvas.io 偶发超时（重试 200） |
| 成本/配额 | 通过本地网关使用模型；本轮未调用任何付费 API、未做图像/视频生成、未消耗付费额度；网关 126 模型的使用限制/计费口径不在本轮核实范围 |
| 项目隔离 | cwd=`C:\central\committee`；正式动画项目在 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation`（只读检查）；研究文档写入 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\` |

### Agent 到底能否“看到”自己的动画？

| 能力 | 现状 | 证据 |
|---|---|---|
| 看单张截图/关键帧 | **能**（模型支持图像输入，`read` 可直接附图） | 本轮读图实测 |
| 看联系表（contact sheet） | **能**（大图可读，细节需放大或分块） | 本轮读 `contact-sheet-2fps.jpg`（5040×2626） |
| 看连续帧序列 | 能逐帧读图，但受上下文与图片数量限制；需要压缩拼图或按镜头抽样 | 设计限制，非工具缺失 |
| 播放/观看视频 | **不能原生播放**；只能抽帧、拼图、输出差异图；实时预览需人工看浏览器或 computer-use | Pi 工具集无视频播放/视频输入接口 |
| 听音频 | **不能**（无音频感知）；听检只能人工或外部工具转写（本机无 ASR） | 项目 M10–M12 既有结论一致 |
| 浏览器实时预览 | `browser` MCP / Playwright 可打开 HTML 并按帧截图；可模拟交互；无法“感受”实时运动节奏 | `browser` skill + 本地实测 |
| 自动检测画面/运动异常 | 可写脚本：像素差分、冻结/黑帧、文字碰撞、OCR、色彩/编码探针；VLM 可按 rubric 审查拼图/关键帧 | FFmpeg filters `freezedetect/blackdetect/ssim/psnr/signalstats/tile` 可用；Tesseract 可用 |
| 播放声音/看视频后“自己评价” | 不能；必须通过抽帧+脚本指标+评审报告，最后人工验收 | 结论 |

**结论**：本机具备“看静帧/拼图 + 定量指标 + 浏览器自动截图”的基础设施，**不具备原生看视频、听音频能力**。因此质量审查必须设计为“抽帧可见化 + 自动化指标 + 独立 VLM 审片 + 人工终验”。

---

## 4. 可直接使用 vs 缺失能力

### 可直接使用（零安装）

- Canvas 2D 逐帧 HTML 动画（现有 `javascript-animation` 技能与 vanadium 项目范式）；WebGL2（Chrome）与 SVG。
- Headless Chrome + Playwright-core 截图（项目局部依赖）；浏览器 MCP。
- FFmpeg（编码/抽帧/滤镜/探针）、ImageMagick、Pillow/numpy/scipy/matplotlib、Tesseract。
- Blender 5.3.0 headless（受限性能，静态/低分辨率可用）。
- Pi 技能系统、codemode、长期记忆 MCP、GitHub/搜索/Context7/Zotero MCP。
- 视觉语言模型（经现有网关，当前模型已支持图片；83/126 网关模型含 image 输入）。

### 缺失 / 受限能力

- 无子 Agent 工具（需安装示例扩展）。
- 无本地 LLM/VLM/图像或视频生成模型（RAM/GPU 不足，不建议安装）。
- 无 Workbench 级 3D 渲染能力；无 CUDA/ROCm；无 Docker Linux 引擎。
- 无 After Effects 类可视化时间线编辑器。
- 无独立视觉回归测试框架（`@playwright/test`、pixelmatch 未装；可自建）。
- 无音频/视频“原生观看”能力（模型只能看抽帧与指标）。
- 无正式动画创作工作区、基准任务、评审 rubric 与经验库（本调研要补的正是这一层）。

---

## 5. 兼容性、风险与推荐部署方式

| 风险/约束 | 依据 | 应对 |
|---|---|---|
| 内存 5.89 GB（空闲 <1.5 GB） | 实测 | 单任务串行；不同时开 Blender + Chrome + 大模型会话；渲染前确认空闲内存；图像批处理用 numpy 流式或缩小尺寸 |
| Blender 无 GPU 计算（Cycles CPU 69.6 s/帧） | 实测 | Blender 只做静帧/参考/低分辨率；不做正式长片 |
| 无 `@motion-canvas` 等依赖全局可用 | npm 实测 | 新工作区用局部 `package.json`，不装全局；引入需用户批准 |
| Windows 编码/路径坑 | `pitfalls.md`：`PYTHONUTF8=1`、PowerShell 5.1 需 UTF-8 BOM、`.cmd/.vbs` 纯 ASCII、npm 11 默认不跑安装脚本 | 统一用 Python/Node 写文件（UTF-8）；脚本头用 `# -*- coding: utf-8 -*-`；避免批处理中文 |
| 图片 token 消耗 | 每张 1080p JPEG 数十万像素级输入 | 拼图/缩略图（如 480×270 tile 或 2000px 长边）审查，原图仅用于关键帧精查 |
| 网关配额/成本未知 | 实测仅有本地网关 | 批量 benchmark 前先向用户确认配额；默认单次少量调用，禁止付费 API |
| 网络不稳 | motioncanvas.io 偶发超时；curl IPv6 失败 | 命令加 `-4`、重试 2–3 次；优先 GitHub API/离线 npm 包 |

**推荐部署方式（本机适配）**：`本地确定性工具（Python/Node/FFmpeg/Chrome）负责生成与度量` + `经现有网关的视觉模型负责看图评审（不新增付费服务）` + `人工终验`. 不装本地模型、不装 Docker 引擎、不安装 3D/2D 大型框架；所有新增依赖将来都走工作区局部安装（npm/pip --user），并先经用户批准。

---

## 6. 本轮研究产物与中间证据

- 研究文档根：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\`
- 中间产物（可删，不属于交付）：`C:\central\temp\ai-research\`（`blender\`、`frames1s\`、`frame-metrics\frame-composition-metrics.json`、`bench_src.mp4`、`amf.mp4`、`x264.mp4`、`webgl_probe.cjs`、`probe_frame.png` 等约 16 MB）。
- 本轮未改变正式项目 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation` 的任何文件（只读检查；git 状态保持只有既有未跟踪 `PROMPT-for-gpt.txt`）。
