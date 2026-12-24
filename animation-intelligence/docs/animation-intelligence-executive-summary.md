# 执行摘要（Animation Intelligence 调研与落地方案）

- 日期：2026-12-24；详细论证见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\animation-intelligence-research-report.md`（及同目录 research/architecture/benchmarks/implementation 文档）。
- 本阶段只作调研与设计：未安装软件、未改正式动画项目、未调用付费服务。

## 1. 当前最大的问题是什么？

**Agent 缺的不是动画代码能力，而是“创作判断 + 看得见自己的作品 + 从反馈中变强”的闭环。**

- 实测审计（`vanadium-frontier-animation` @ `9b9aae2`）：13/13 镜相机中心恒为 (960,540)（只轻推 1.0→1.05–1.10）；`rv()` 淡入 95 次、仅 2 个缓动函数；13 张静帧前景覆盖率均值 13.3%、质心几乎全在画面正中；2 fps 联系表显示 13 镜同一版式（顶标题+中图+底注），无多方向记录、无 VLM 审片、无视觉回归、无重复检测。工程侧却是 L3（确定性逐帧、124+ 测试、事务化发布）。
- 根因：能看静帧（实测 `read` 读图成功）却没把“看片评审”做成步骤/规则/产物；`animation-principles` 写了 12 原则却未落到实现；故事板/相机数据模型只支持 cx/cy/k；没有多样性门禁；经验不沉淀。

## 2. 最值得优先建设的三项能力

1. **独立视觉审查（双轨 QA + 隔离 Reviewer）**：自动指标/布局碰撞/OCR/探针 + 隔离上下文的 VLM 审片（带帧号/坐标/证据的 rubric 报告）+ 人工终验；用 10 项植入缺陷校准（召回≥8/10）。
2. **导演与多方向决策 + 反套路机制**：每个任务强制 ≥2 个概念级不同方向（真实样帧）→ 人/评审选向；视觉指纹（重心/覆盖率/入场/镜头类型）跨镜/跨任务对比；反重复红线 R1–R9。
3. **可复用视觉 QA 工具包 + 帧驱动创作资产**：`capture_frames / contact_sheet / frame_metrics / layout_check / video_probe / review_packet` 从 vanadium 项目脚本抽象到独立工作区；缓动/预备/跟随/弧线/视差等运动配方。

## 3. 推荐的本机技术架构

- **引擎/渲染**：Canvas 2D 纯函数 HTML + 同页 SVG（主力）；Playwright-core + Chrome 逐帧截图；FFmpeg libx264 + BT.709 四标签 + AAC + faststart；Python(numpy/Pillow/FFmpeg) 度量；2.5D 分层/视差做空间感。
- **不引入**：Motion Canvas / Remotion / GSAP / Manim / 本地 VLM / 图像/视频生成 API（P3 可做 Motion Canvas 单题对照；three.js 仅在真实 3D 需求出现时局部引入；Blender 5.3.0 只做离线静帧/参考，实测 Cycles CPU 69.6 s/帧、EEVEE 9.16 s/帧，不做长片）。
- **Agent 组织**：Pi 单主会话（Director 模式，按阶段切技能）+ 确定性检查工具 + **隔离上下文的独立 Reviewer 子 Agent**（需用户批准安装 Pi 官方 `subagent` 示例扩展；退路=人工新会话）。不搞 7 个常驻 Agent（本机 RAM 5.89 GB、空闲 0.9–1.4 GB）。
- **工作区**：新建 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`（git；P0 经批准才建）；研究文档在 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\`。

## 4. 第一阶段（P0→P1）具体做什么

- **P0（0.5 天）**：建 `animation-lab` 目录与 git；`npm init -y && npm i -D playwright-core@1.66.1`（仅工作区 14 MB，无管理员）；截图验证链路；复制研究文档进 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\docs\research\`。
- **P1（2–3 天）**：实现并自测 8 个确定性工具（抽帧/联系表/布局碰撞/帧指标/OCR/视频探针/评审包/契约检查）+ 评审模板 + 10 项植入缺陷样本；在 `vanadium` 全片**只读**跑一遍验证（0 误报、A 轨可拦截文字/闪烁/出格等）。
- 之后 P2（3–5 天）：知识库 v1（25–35 条）+ 4 新技能+1 升级 + Reviewer 校准 + 7 题 brief 定稿 + 2 题试点。

## 5. 整体建设分成几个阶段

**5 个阶段**：P0 工作区（0.5 天）→ P1 QA 工具与评审协议（2–3 天）→ P2 知识/技能/Reviewer/题与试点（3–5 天）→ P3 7 题两轮对照基准（1–2 周）→ 门禁判定 → P4 持续进化/正式项目。无系统级安装。

## 6. 预计时间与资源

- 时间：P0–P2 约 1 周；P3 约 1–2 周（总 2–3 周，取决于模型额度与执行效率）。
- 成本：软件/订阅/付费 API = **0 元**；唯一外部成本是现有 `ai-gateway-hub` 的模型调用（P2 试点少量、P3 为 2×7 题多轮生成+评审，**须先确认额度/计费口径**）；CPU 渲染每片 ≤5 分钟；磁盘 P0–P2 <1 GB，P3 temp 1–5 GB（可清）；不花钱、不下载大模型、不需要管理员权限。

## 7. 哪些工作可以立即开始

拿到一次性批准后第一小时即可开始：建 `animation-lab` → 局部装 playwright-core → 截第一张 1080p 图 → 复制文档 → 首提交；随后写 `capture_frames.mjs`/`contact_sheet.py` 并对 `vanadium` 只读生成联系表/指标作为工具验收。

## 8. 哪些事项需要用户批准（一次性）

1. 新建工作区 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\`（git）。
2. 工作区局部 `npm i -D playwright-core@1.66.1`。
3. 复制 Pi 官方 `subagent` 示例到 `~/.pi/agent/extensions/subagent/` 并新建 `~/.pi/agent/agents\visual-reviewer.md`（`/reload`）。
4. 确认现有模型网关额度/计费口径，选定 P2–P3 的 Reviewer 模型（不新增付费 API）。
5. P2 末将 4 新 + 1 升级技能写入 `C:\tools\agent-skills` 并同步 `~/.pi/agent/skills`（届时再发清单）。

**默认不做**：不购买服务/积分；不改 `vanadium-frontier-animation` 任何文件；不改系统/代理/全局环境；不装本地模型/图像生成；不写入长期记忆。

**最终目标**：用可重复的 7 题基准 + 反重复红线 + 独立评审 + 人工终验证明能力提升（2026-12-24 实测基线为审计 L1/L2/L3 混合）。达标门槛：7 题平均 ≥80、任一题 ≥65、反重复全过、QA 植入缺陷≥8/10、人工认可；未达标继续冻结正式动画制作，不把“写了文档/装了工具”当提升。
