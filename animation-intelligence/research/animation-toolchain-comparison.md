# 动画技术栈调研与本机选型

- 调研日期：2026-12-24
- 证据口径：版本/许可证/活跃度来自 npm registry 查询（`npm view`）与 GitHub API（`mcp__github__*`）2026-12-24 读数；官方文档/仓库正文经官方 URL 读取；本地实测来自 `C:\central\temp\ai-research\` 与 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\local-environment-inventory.md`。未安装、未购买任何新工具。
- 读表说明：**结论**列 = `保留`（已在用且必须保留）/`优先引入`（下一步建设）/`试验`（可选小规模验证）/`暂不引入`/`未来可选`。

---

## 1. 2D 程序化 / 矢量 / 时间线动画

| 工具 | 功能（能解决什么） | 本机兼容 | 性能 | Agent 学习成本 | 自动化 | 可控性 | 可编辑性 | 输出质量 | 依赖 | 成本 | 维护/活跃 | 风险 | 结论 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Canvas 2D（浏览器原生）** | 逐帧 2D 绘制、粒子、遮罩、路径、文字 | 已用；Chrome 159 实测 | 现有流水线 0.12 s/帧（1080p 截图+管道，5m05s/2596 帧） | 低（已有 `javascript-animation` 技能+模板） | 高（`page.evaluate(draw)`→截图→FFmpeg） | 极高（每像素由代码决定） | 代码级可编辑 | 高（清晰矢量感/可控） | 无；仅需 Chrome + playwright-core | 免费 | Web 标准长期稳定 | 所有原语需自己造；无自动布局/文字排版 | **保留（主力）** |
| **SVG（浏览器原生）** | 清晰矢量、DOM 可测、可编辑、文字排版 | 已用（Chrome 原生） | 数百元素内流畅；万级粒子弱 | 低-中 | 中（DOM/属性，需 JS 驱动时间） | 高（精确坐标） | **最高**（文件即矢量，可手改） | 高（矢量/印刷级） | 无 | 免费 | 标准 | CSS 动画非帧确定；大量节点会卡 | **保留/优先纳入能力**（作为 Canvas 的同页手段） |
| **WebGL2（原生）** | GPU 着色器、百万粒子、后处理 | 实测可用（ANGLE AMD D3D11，MAX_TEXTURE 16384） | 空载探针 200 次全屏 clear 2 ms；真实场景未测 | 高（GLSL/状态机） | 中-高（需自建渲染循环+截图） | 极高 | 代码级 | 高（可做发光/模糊/场） | 无 | 免费 | 标准 | 调试难；本机 iGPU 性能有限；WebGPU 未测不假设 | 未来可选（仅当效果需要时） |
| **Three.js** | 3D/2.5D 场景、相机、材质、光照、GLTF 资产 | Chrome WebGL 可用；npm 0.188.0 | 本机 iGPU 性能中低；复杂 PBR 场景需降级 | 中-高（场景图/材质/相机） | 高（可 headless Chrome 渲染逐帧） | 高（真实 3D 坐标） | 中（代码+模型资产） | 高（3D 光照可达专业感） | ESM 单包 + Chrome；无需构建即可 vendored | 免费 MIT | 极活跃（122,499★，2026-12-24 推送） | 3D 资产制作/调试成本高；本机渲染性能瓶颈 | **未来可选**（遇到真实 3D 需求再引入，P3 小试验） |
| **Motion Canvas**（`@motion-canvas/*` 3.17.2） | 用 TypeScript generator 逐帧写场景 + 编辑器实时预览，面向信息型矢量动画与旁白同步；官方文档明确“不是传统视频剪辑替代品” | 未安装；Node 26/Vite 可运行（推断） | 未测；其预览走浏览器，渲染在编辑器导出图像序列→FFmpeg | 中（generator/信号/场景树/TS+Vite） | 中（官方文档的渲染是编辑器 `Video Settings` 的 RENDER 按钮→/output 图片序列，需手工再 FFmpeg；**无官方 headless CLI 文档**） | 高（时间受信号/帧率控制） | 高（TS + 编辑器可手改） | 高（矢量清晰） | `@motion-canvas/core|2d|ui|vite-plugin|ffmpeg|create|player`；版本 3.17.2（npm time.modified 2025-02-16，GitHub 仓库 21,601★，最近推送 2026-07-02） | 免费 MIT | 维护中等（issue 181 开放；发布节律放慢） | 新项目脚手架/Toolchain 重；无 headless 原生路径需额外接 Chrome；与现有纯函数 HTML 工程范式分叉 | **暂不引入（P3 可做一次小规模 pilot 对照）** |
| **Remotion**（4.0.551） | React 组件式视频；`useCurrentFrame()` 帧确定；`npx remotion render/still` 官方 CLI headless 渲染 | 未安装；Node/Chromium 可运行（推断） | 未测；React+Chromium 逐帧 | 中（React/Hooks + 其 CLI） | 高（官方 CLI still/render + compositions；`@remotion/renderer` 可编程） | 高（帧驱动） | 高（组件代码） | 高（HTML/CSS/Canvas/SVG 均可） | 大量 npm 依赖 + 下载/管理 Chrome Headless Shell；建议工作区局部安装 | 许可证：**Remotion License 自定义**——LICENSE.md 明确个人与小公司可免费（含商业），达到规模的公司需公司许可（当前用户为个人使用，落在免费条款内，但条款可能变化，非 OSI 开源许可） | 极活跃（81,264★，2026-12-24 推送；4.0.551） | 依赖体积与版本耦合（React 19/20 兼容）；对本项目已有轻量管线是“杀鸡用牛刀”；许可证需随条款复核 | **暂不引入**；若日后转向 React 组件化/团队协作可重评 |
| **GSAP**（3.15.1） | 高性能 JS 补间时间线/DOM/SVG/Canvas 动效 | Node/浏览器可运行；未装 | 成熟高性能 | 中（timeline/tween/plugins） | 中（可程序控制，但默认按真实时间播放；帧精确渲染需 `seek()`/tick 控制） | 中-高（时间线可 seek） | 代码级 | 高 | 单文件/ESM；无构建可用 | 免费但**非 OSI 开源**：Standard "No Charge" GSAP License（禁止用于“让用户免代码制作动画”的工具等限制） | 活跃（32,946★，2026-11 推送；3.15.1） | 有状态时间线需额外约束才能保证帧确定性；许可含使用限制 | **暂不引入**（本项目已有自写缓动/时间模型；需要插件时再评估） |
| **anime.js**（5.1.0） | 轻量动画引擎（JS 对象/CSS/SVG/WAAPI） | 未装；npm 可装 | 轻量 | 低-中 | 中 | 中 | 代码级 | 中-高 | 单包 | 免费 MIT | 较活跃（5.1.0，2026-12 更新） | 同样有状态时间线/WAAPI 与帧确定性冲突；功能可被自写/GSAP 替代 | **暂不引入** |
| **Lottie / lottie-web**（5.13.0） | 播放 AE 导出的 JSON 矢量动画 | 未装；npm 可装 | 播放轻量 | 低（仅播放） | 低（无创作管线；需先在 AE/其他工具做） | 低-中（关键帧可编辑但非代码生成） | 高（JSON） | 高 | 单包 | 免费 MIT | 3.15? 否：**5.13.0，npm modified 2025-05-21**；airbnb/lottie-web 经典库更新放缓 | 需要 After Effects 创作端（本机没有）；作为“AI 生成资产”无法直接产出可编辑 Lottie | **不纳入**（除非将来导入现成 Lottie 资产） |
| **D3**（7.9.2） | 数据绑定/SVG 图表/比例尺/布局 | 未装；浏览器可用 | 中（数据量小-中） | 中 | 高（数据→SVG） | 高 | 高（SVG DOM） | 高（图表规范） | 单包 | 免费 ISC | 稳定（7.9.2，2026-11 更新） | 需要自己写动画时间线；图表场景可用更简单方案替代 | **可选**（数据可视化基准任务/真实图表时再引入） |
| **Vega-Lite**（6.5.0） | 声明式统计图 JSON 规范 + 渲染 | 未装；Can embed Vega | 中 | 中 | 高（JSON 图表规范一致性好） | 中（图型约束） | 高（JSON） | 高（科研图表） | 单包 + vega | 免费 BSD-3 | 活跃（6.5.0，2026-10） | 动效控制弱；与科学图表需求匹配但引入新 DSL | **未来可选**（数据可视化专门任务） |
| **Manim Community**（0.22.1） | Python 数学/技术动画（LaTeX 公式强） | 未装；Windows 需 cairo/pango 等系统库（pip 装的是 wheel 但依赖链重，且 MiKTeX 已装） | 未测 | 中-高（Manim API/LaTeX） | 高（`manim render` CLI） | 高（数学精确） | 高（Python 场景） | 高（数学/公式） | Python 包 + 系统库；本机 Python 3.13 | 免费 MIT | 活跃（0.22.1；ManimCE） | Windows 依赖折腾；与课堂科普动画主栈（网页 Canvas）分叉；本机无安装 | **未来可选**（仅当基准任务需要 LaTeX 公式动画，或改为“先不做”） |

---

## 2. 3D 与 2.5D

| 工具 | 功能 | 本机兼容 | 性能实测 | 学习成本 | 自动化 | 结论 | 备注 |
|---|---|---|---|---|---|---|---|
| **Blender 5.3.0** | 建模/雕刻/材质/绑定/动画/物理/渲染/视频序列 | **已安装**（`C:\Program Files\Blender Foundation\Blender 5.3`，0.92 GB）；`blender -b --factory-startup --python` 实测通过 | Cycles CPU 1080p 16spp **69.59 s/帧**；EEVEE 1080p **9.16 s/帧**；480×270 Cycles 8spp 3.29 s/帧；`HIPEW initialization failed`，compute devices 仅 CPU；Workbench 枚举取不到 | 高 | 高（`-b -P script.py`；`-o`、`-f`/`-a` 渲染输出；官方 CLI 文档已读） | **保留（作为可选 3D 资产/静帧工具，不做本机长片渲染）** | 适合：关键静帧、3D 结构参考、低帧数 turntable/previs；不适合 2596 帧 3D。已装 Blender MCP（mifblender，需 Blender 运行） |
| 真 3D 引擎/GPU 渲染（Cycles GPU、Unreal、Unity 等） | 高质量 CGI | 本机无 CUDA/ROCm，iGPU 2 GB；不现实 | — | — | — | **不引入** | 硬件不支持 |
| **2.5D 分层（方法，不新增软件）** | Canvas/SVG 分层 + 视差 + 透视投影/等距投影 | 现有 Chrome/Canvas 即可 | 与 2D 同量级 | 中 | 高 | **优先纳入** | 替代昂贵 3D 的“空间感”手段；写进知识库与技法库 |

---

## 3. 视频制作、渲染与验证

| 工具 | 用途/事实 | 本机状态 | 结论 |
|---|---|---|---|
| **FFmpeg 9.1** | 编码（libx264/libx265/AMF）、封装、抽取帧、联系表（tile）、`freezedetect`/`blackdetect`/`ssim`/`psnr`/`signalstats`/`vidstabdetect`/`mestimate`/`minterpolate` 等滤镜（`ffmpeg -filters` 实测存在） | 已装；9.1-full_build | **保留（必需）** |
| **Playwright-core 1.66.1 + Chrome 159** | 打开 HTML、`page.evaluate(draw)`、`page.screenshot`、CDP；真实渲染路径 | 已装（项目局部 14 MB）；headless Chrome 实测可用 | **保留（必需）**；新工作区局部 `npm i playwright-core`（不装全局） |
| **@playwright/test** | 官方测试运行器；`expect(page).toHaveScreenshot()` 视觉对比（可设 threshold/maxDiffPixels，官方文档提示渲染随 OS/硬件/字体变化） | 未安装 | **暂不引入**（我们已有自写逐帧/指标管线；若需测试框架可用，但别为了 snapshot 再拉依赖） |
| **pixelmatch 8.0.0 / odiff-bin 4.5.1** | 快速像素 diff/抗锯齿容忍 | 未安装 | **暂不引入**（numpy/Pillow 足以自写 SSIM/阈值 diff；量级增大再考虑 odiff） |
| **Tesseract 5.5.3 + chi_sim** | OCR 文字可见性/断字/溢出辅助 | 已装；实测可读中文（1.5–3.6 s/帧 1080p） | **保留（可选检查）** |
| **ImageMagick 7.1.2** | 拼图/缩放/格式转换 | 已装 | 保留备用（多数场景 Pillow/FFmpeg 更可控） |
| **Python numpy/Pillow/scipy/matplotlib** | 帧指标、差分、统计、图表 | 已装 | **保留（必需）** |

---

## 4. 视觉审查与 AI 辅助

| 工具/能力 | 事实 | 本机可用性 | 结论 |
|---|---|---|---|
| **Pi `read` 图片 + 网关视觉模型** | 模型目录 `models-store.json`：ai-gateway-hub 126 个模型中 83 个 `input` 含 `image`；当前模型 `workbuddy/deepseek-v4.1-flash` 明确含 `image`；本轮已实测读图 | **可用（现有账号/网关）** | **保留（VLM 审片主力）**；不新增 API |
| **本地 VLM / Ollama / llama.cpp** | 未装；RAM 5.89 GB（可用 0.9–1.4 GB）、iGPU 2 GB、无 CUDA/ROCm；onnxruntime 有但无模型 | 不可行/不建议 | **不引入**（详见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\local-deployment-plan.md`） |
| **图像生成/编辑模型**（云端或本地） | 未配置任何图像生成 API；本地无扩散模型（disk/GPU 不够）；LangChain 经验亦指出“生成的漂亮图片 ≠ 可编辑可连续动画资产” | 不买不用 | **暂不引入**；仅未来若用户批准且提供免费/已有额度，用于**情绪板/参考草图**，不进入正式可控动画管线 |
| **视频生成模型** | 无；成本/可控性/科学准确性风险最大（生成视频难以逐帧修改与保证事实），不适合本项目“科学准确+可迭代”需求 | 不可用 | **不引入** |
| **ASR / 音频分析** | 无（不可听）；项目人工听检已建立 | 无 | 维持人工听检；未来可选量测（音量/静音/削波）用 FFmpeg `volumedetect`/`silencedetect` 即可 |
| **独立 Reviewer（子 Agent）** | Pi 官方示例 `examples/extensions/subagent/`（未装）；spawn 独立 `pi` 进程、隔离上下文；可单/并行/链式 | 需用户批准后安装到 `~/.pi/agent/extensions/subagent/` | **优先引入（P2，需批准）**；退路 = 人工开新会话做 reviewer |
| **LangChain design-agent（参考架构，不引入代码）** | 官方博客（2026-10-27）与开源仓库（Apache-2.0，847★）：知识四层（skills/wiki/gates/memory）；HyperFrames（GSAP 时间线）+ 自研 motion-studio canvas 引擎（每帧混合最多 16 个时刻做运动模糊）；代码强制 storyboard→animatic→production；异步子 Agent；评审者自己的检查（跟踪 ribbon 是否粘住鸟尾）；记忆 200 行索引、快慢双循环学习 | 仅借鉴方法论 | **方法论参考**；不整体搬运（其依赖 Managed Agents/Paper/Slack/Linux sandbox，本机不匹配） |

---

## 5. 本机选型决策（明确推荐）

| 分层 | 采用 | 理由 |
|---|---|---|
| **主力动画引擎** | Canvas 2D（纯函数帧驱动，单文件 HTML） + SVG 同页混用 | 已有成熟流水线、零依赖、确定性、可逐帧截图、本机最快；SVG 补精确矢量/可编辑/文字测量 |
| **渲染** | Playwright-core + Chrome 逐帧截图 → FFmpeg libx264（BT.709 四标签） + AAC + faststart | 实测 2596 帧约 5 分钟；M12 已验证提升前探针/色彩标签 |
| **可选 3D/空间感** | 先 2.5D 分层/视差（现有栈）；确有 3D 需求时再引入 three.js（本地 vendored ESM）；Blender 只用于静帧/参考 | 本机 GPU/内存/Blender 实测性能限制；three.js 活跃 MIT，Chrome WebGL2 可用 |
| **不引入（现在）** | Motion Canvas、Remotion、GSAP、anime.js、Lottie、Manim、D3/Vega（除非专门数据任务）、@playwright/test、pixelmatch/odiff、Docker、本地 VLM、图像/视频生成 API | 避免多套时间线/依赖/许可风险；现有栈 + 自建工具足够 P0–P3 |
| **试验候选（P3）** | Motion Canvas（仅 1 个基准任务对照）；three.js（仅 2.5D/3D 需求出现）；D3/Vega-Lite（仅数据可视化任务） | 用基准结果而非宣传决定，不预装 |

**成本**：以上所有采用/暂不引入项均无需付费、无需新账号；唯一外部消耗是现有模型网关（126 模型）的调用额度——批量基准前须经用户确认额度/计费口径。**无管理员权限需求**：新工作区只用工作区局部 `npm i`/`pip install --user`（届时另行批准）。
