# 现有动画能力审计 —— 以 `vanadium-frontier-animation` 为案例

- 审计日期：2026-12-24；项目：`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation`（GitHub `ChangGuanDaoRen/vanadium-frontier-animation`）
- 审计版本：`main` @ `9b9aae2badce8d4e42227c5ce486009666029553`（M12 完成，正式版本 v1.0.2）
- 方式：**只读**检查源码、数据、文档、抽帧与指标；未修改项目任何文件。中间指标在 `C:\central\temp\ai-research\frame-metrics\frame-composition-metrics.json`。
- 能力等级（本文统一）：**L0** 无 / **L1** 临时或模板化（能出活但靠固定套路）/ **L2** 可重复且有一致方法 / **L3** 可验证、可复盘、可迭代 / **L4** 能按题材自适应创新并稳定达到专业验收。

> 审计对象是“Agent + 现有技能 + 现有项目工程”的整体能力，而不是给这部片子打艺术分。该项目作为**课堂科普投影**目标是达成的（M11/M12 验收），但它在“通用动画创作能力”上的上限恰好暴露出 Agent 当前的短板。

---

## 1. 项目快照 [实测]

| 项目 | 读数 |
|---|---|
| 形态 | 单文件 Canvas 2D HTML（零外部资源、无音频）+ 13 条旁白 WAV + MP4 + SRT + 发布 ZIP；1920×1080 / 30 fps / 2596 帧 / 86.5324 s |
| 源码规模 | `src/core.js` 209 行、`src/main.js` 146 行、`src/scenes.js` 690 行、`src/style.css` 13 行（共 1058 行）；`tools/render-film.mjs` 123 行；另有 Python 检查器/建模脚本 20+ 个 |
| 场景结构 | 13 个 `sceneNN(t, dur)` 函数顺序注册在 `SCENES`，**一镜一句**；镜头时长 4.90–8.37 s；每镜为独立信息图布局 |
| 时间控制 | `draw(frame)` 纯函数按帧求值；`main.js` 中 `t = frame / FPS - shot.start_sec`；每镜 `camAt()` 线性插值 + `easeInOut` |
| 相机 | `withCamera(cam)` 只做平移+缩放；**13/13 镜 `cx,cy` 恒为 (960,540) → (960,540)**；缩放：12 镜缓慢推近（1.0→1.05–1.10），S01 0.94→1.06，仅 S13 拉远（1.08→0.98）；无横摇/俯仰/旋转/视差/焦点变化 |
| 镜头切换 | 每帧只画当前镜（`SCENES[idx]`）；**镜头间为硬切**（`docs/10` 明确写“硬切、共享世界语汇”）；没有转场系统（无叠化/划像/遮罩揭示/匹配转场） |
| 绘制原语 | `core.js` 提供 line/arrow/rrect/dot/arcArrow/txt/pill/claim；`scenes.js` 中 `ctx.clip` 6、`createLinearGradient` 1、`rrect` 20、`arrow` 6、`dot` 15、`line` 30+；**`rotate`/`translate`/`bezier`/`shadow`/`filter blur`/径向渐变 = 0**；`ctx.ellipse` 4、`roundRect` 1、`setLineDash` 8 |
| 缓动/动效 | 只有 2 个缓动函数：`easeInOut`（三次）、`easeOut`（三次）；`rv(t,t0,d)=easeOut(prog)` 在 `scenes.js` 被调用 **95 次**（主要是 0.35 s 淡入/短滑入）；`alpha` 参数出现 109 次；`scenes.js` 内 `easeInOut` 直接使用 5 处、`easeOut` 2 处；无弹簧/回弹/预备/跟随/次级动作/路径弧线（点沿直线或简单正弦） |
| 程序化粒子 | `ionField()`（确定性 hash2 散布 + 周期运动）、`pipeFlow()`（虚线流动）；无独立粒子系统/物理模拟 |
| 视觉规范 | 纸面 `#F3EFE4` + 墨色 `#1E1C18`；价态五色（V²⁺紫、V³⁺绿、V⁴⁺蓝、V⁵⁺金、cross 红）、质子青 `#1A6B7A`；语义色带解释；标题 96 px 重黑体、注记 34–40 px |
| 工程与校验 | 证据/脚本/音频/时间轴/分镜/最终资产/ZIP 契约/发布状态等 Python 检查 + 真实 Chrome 资产检查 + 布局碰撞检查（`--every 0.1`，866 帧 CLEAN）+ 单元/浏览器回归 124+ 项；M12 发布链路事务化/颜色标签强制；`node tools/render-film.mjs` 全片约 5 分 05 秒 |
| 评审证据 | `docs/10`（分镜与视觉方向）、`docs/11`（生产 QA）、`docs/17`/`18`/`21`（发布/加固报告）；`frames/` 22 个静帧/联系表/暂停帧；全部是**人指定样本**的检查 |
| 既有 Skills | `animation-principles`（缓动/时长/12 原则/Graph Editor）、`javascript-animation`（单文件 Canvas 2D 工作流+自检）、`explainer-video`（解释片脚本→分镜→Remotion 流水线）；无导演、视觉设计、分镜、视觉审片、科学可视化的专门 skill |

### 1.1 抽帧实测指标（13 张代表静帧 / 1 fps 全片）

| 指标 | 读数 | 含义 |
|---|---|---|
| 非纸张前景覆盖率（13 张 still） | 6.5%–26.3%，均值 13.3% | 画面大部分是背景纸；主体占比小且各镜相近 |
| 前景质心相对屏幕中心偏移 | 平均 \|cx\| = 0.028W，平均 \|cy\| = 0.051H；最大 \|cx\| 0.137 | **几乎全部镜头的视觉重心都在画面正中** |
| 左右对称差（0–255，越大越不对称） | 7.62–24.72，均值 14.09 | 构图总体偏中轴对称的信息图式 |
| 每帧量化色数（RGB 3 bit 分桶去重） | 23–140，中位 68 | 色彩克制一致，但画面层次手段有限 |
| 1 fps 抽帧相邻秒平均亮度差（87 张，86 对） | 均值 10.26，中位 8.80，p10 4.26，最小 1.82，最大 30.63 | **没有冻结/空白秒**（0 个 <1.0；0 个 <0.15）；持续有运动（粒子/虚线/推近） |
| 分镜内 1 fps 差异均值 | 7.46（S11）–14.31（S07） | 每镜都有持续运动，但主要来自同一套漂浮粒子/流动虚线/推镜 |
| 2 fps 联系表（`frames/contact-sheet-2fps.jpg`）人工目检 | 13 镜视觉公式高度一致：顶部居中 96 px 标题 → 中间大示意结构（池/箱/膜/仪表/曲线/柱）→ 结构下方 40–56 px 标签 → 右下角“示意图，非严格比例” | 观众 3 秒即可预测下一镜的样子；题材差异（原理、尺寸、数据、结果）被同一版式吞并 |

---

## 2. 六维度能力审计

### 2.1 动画导演能力 —— **L1（模板化叙事，缺真正导演决策）**

| 子项 | 现状 | 证据 |
|---|---|---|
| 理解内容/选动态呈现 | 有：能把“抑制交叉 vs 传质子”做成粒子趋近/穿过；把尺寸做成刻度 | `scenes.js` scene04/08；`docs/10` 分镜 |
| 多创意方向 | **无证据**：项目只保存了一个最终视觉方向（纸面教科书风），没有 2–3 个方向的比较稿；M2 决策只选了风格类别 | `docs/09-production-decisions.md` D1–D7；`docs/10` |
| 视觉隐喻 | 单一隐喻系统（电池箱、膜、离子球）从头用到尾；没有第二套隐喻做对照或递进 | `scenes.js` 13 镜 |
| 信息揭示顺序 | 有：每镜用 `rv(t,...)` 在 0.05–1.0 s 依次揭示文本；但顺序基本恒定（标题→结构→标签） | 各 `sceneNN` 开头 10 行 |
| 注意力控制 | 弱：13 镜重心全在中轴；没有前景/背景层次、暗场聚焦、画外引导；靠“新元素淡入”而不是“视觉事件”转移注意 | 见 §1.1 质心/对称数据；`contact-sheet-2fps.jpg` |
| 镜头间关系 | 只有硬切 + 同一世界语汇；无“承接上一镜动作/形状”的设计（设计文档认可硬切） | `docs/10` 原则段 |
| **实际缺陷** | ① 一个版式套 13 镜；② 无 direction options 流程；③ 无节奏曲线（每镜 5.3–8.4 s 均匀长度，只有停留长短差异）；④ 没有片头钩子/片尾收束的视觉设计（片尾是最后一条信息图） | |
| **原因** | Skills 只覆盖“原则/工具”，没有要求产出多方向与导演说明；工作流直接从“脚本+分镜”进制作；缺少评审 gate | |
| **优先级** | **P0**（决定上限） | |

### 2.2 视觉设计能力 —— **L2（有体系但手段单薄）**

| 子项 | 现状 | 证据 |
|---|---|---|
| 构图 | 一致但单一：中轴信息图、标题顶置、注记右下；主体覆盖率低 | §1.1 |
| 色彩 | 好：价态语义色固定（V²⁺/V³⁺/V⁴⁺/V⁵⁺）、对比度校验（质子青 5.33）；纸面+墨色统一 | `core.js` `C`；`docs/11` |
| 视觉层级 | 中：字号层级清晰（96/48/40/34）；但层次主要靠字号+透明度，缺大小对比、明暗、景深、遮挡与虚实 | `scenes.js` |
| 空间感/透视 | 弱：2D 平面示意图；无透视/视差/景深/前后景；`withCamera` 只有缩放 | `core.js`、`main.js` |
| 形态/材质/光影/纹理 | 弱：几乎纯色填充+描边；纸面有程序纹理（grid+grain+vignette 42000 点）；无 shadowBlur、无模糊、无高光、无径向渐变、无混合模式 | `makePaper()`；grep 计数 |
| 画面丰富度 | 中低：每帧色数中位 68，但多为抗锯齿过渡色；画面靠文字+线框+小球撑起 | §1.1 |
| 风格一致性 | 强：同一套色/字/纸/线框贯穿 13 镜 | 13 镜共用 `core.js` 原语 |
| **实际缺陷** | ① 画面信息密度低（前景覆盖率均值 13.3%），“看得到很多纸、看不到多少画面”；② 没有明暗/景深/材质手段形成“视觉事件”；③ 无插画/图像/纹理资产，全部即时绘制的几何示意 | |
| **原因** | 工程约束（零外部资源）+ 手工 primitive 少 + 未引入 SVG/位图资产管线；知识层面有视觉原则但缺“实现这些原则的技法库” | |
| **优先级** | **P1**（与 P0 导演绑定：先有视觉策略再谈技法） | |

### 2.3 动画技法能力 —— **L1.5（缓动单一，物理感弱）**

| 子项 | 现状 | 证据 |
|---|---|---|
| 缓入缓出 | 有 `easeOut`/`easeInOut` 三次方；无自定义 cubic-bezier、无 easing 曲线库 | `core.js` 第 20–21 行 |
| 关键帧/时间线 | 逐帧函数（frame-driven）确定性好；无关键帧轨道/曲线编辑数据；一切靠 `t` 算术 | `main.js`、`scenes.js` |
| 惯性/跟随/重叠/次级 | **几乎无**：只有粒子直线/正弦运动与透明度淡入；无 overshoot、无 spring、无 anticipation、无 follow-through（盾牌小元素没有滞后/回弹） | grep：无 spring/overshoot/elastic；`rv()` 95 次 |
| 物体变形 | 无 morph/形变（尺寸缩小是 lerp 宽度）；无路径 morph | `scenes.js` scene08 |
| 路径运动 | 直线与简单正弦；无曲线路径、无贝塞尔（`bezier=0`）、无绕行弧线 | grep |
| 粒子系统 | 有确定性 `ionField`（位置=hash 相位正弦），无速度/受力/碰撞/生命周期/景深层 | `scenes.js` 33 行起 |
| 复杂编排 | 每镜独立函数，镜内基本是“同时铺一屏，各自淡入”；无多阶段事件编排（除个别粒子循环） | `scenes.js` |
| 自然感诊断 | 动效“能看但不活”：重量、节奏差、焦点转移都弱 | §1.1 / 联系表 |
| **实际缺陷** | ① 95 次 `rv` 淡入是主运动语汇；② 2 个缓动函数对 13 镜；③ 无旋转/位移变换叠加的复合运动；④ 无预备/跟随/回弹，所以“物理可信度”低 | |
| **原因** | `core.js` 只提供最小 primitives；`animation-principles` 技能已写了大量原则与数值，但**没有被工作流强制、也没有参考实现**；模型在“零依赖手写 canvas”场景退化到默认淡入 | |
| **优先级** | **P0** | |

### 2.4 镜头语言能力 —— **L1（仅推拉）**

| 子项 | 现状 |
|---|---|
| 景别 | 无明确景别设计；都是“中景全图” |
| 推拉 | 有：缓推 1.0→1.05–1.10（很轻） |
| 摇移/俯仰/环绕/跟踪 | **完全没有**（所有 cam center 固定） |
| 视差/焦点变化 | 无（没有分层场景；`withCamera` 单层同缩放） |
| 连续镜头 | 无：每句硬切一次；没有“一个连续长镜头穿过多个信息区” |
| 转场设计 | 无转场代码；硬切 |
| **实际缺陷** | 镜头运动千篇一律（12/13 同方向轻微推近，幅度差 <0.05），观众对运动无感知；没有利用镜头引导视线；没有空间连续感；没有一处“从宏观看到微观”的连续镜头 |
| **原因** | 故事板数据结构本身只有 `camera.from/to` 的 `cx,cy,k`（`data/storyboard.json`），没有旋转/路径/分层视差/焦点；`check_storyboard.py` 也只校验这一形状；工具链与技能没有镜头设计方法 |
| **优先级** | **P0** |

### 2.5 动画工程能力 —— **L3（强项，但偏“正确性工程”）**

证据（正面）：

- 确定性：`draw(frame)` 纯函数；随机用 `hash2`；无 `Math.random`/`Date`；`timeline` 由绝对秒取整；整片 2596 帧可任意 seek。
- 工程化：单文件 HTML 零外部资源、无音频；`index.html` 由 `build-html.mjs` 生成；`render-film.mjs` 逐帧 `page.evaluate(draw)`→截图→`libx264 yuv420p`→`AAC`→faststart→ffprobe 校验（M12 起强制 BT.709 四标签+帧数+AAC 参数，失败删候选不动正式 MP4）。
- 自动化校验：证据/脚本/音频/时间轴/分镜/最终资产/发布状态/ZIP 契约（`tools/release_zip.py` 内存校验、无解压）/布局碰撞（866 帧）/资产 live 检查/听检工作台回归/124 项 Python 测试 + 33 项浏览器检查 + 18 项色彩检查。
- 发布链事务安全：M12 重写了打包与状态更新（验证通过才提升、默认拒绝覆盖已有 ZIP、原子写）。

不足：

- 校验偏重“文字/资产/文件一致”，**没有画面质量、运动质量、构图/层次/多样性校验**（`layout-check.mjs` 只查“文字×文字重叠、文字半压 keep 框”，不查形状碰撞、留白分布、主体占比、运动连续性）。
- 这些检查是项目专属脚本（在 `tools/`），不是可复用动画工作室工具；新项目要从零再写。
- 没有“既有资产复用库”：13 个场景手工绘制，跨项目无法复用（这是刻意的单文件约束，但能力体系需要模板/组件层）。

**等级**：**L3**（工程可靠性/可复现性达标；**P2** 优先级——补可复用 QA 工具，不是最急）。

### 2.6 视觉审查能力 —— **L1（人工目检为主，无系统化视觉审查）**

| 项 | 现状 |
|---|---|
| 元素位置/越界/重叠 | 部分自动：`window.LAYOUT` + `layout-check.mjs`（仅文字碰撞/文字压框）；资产 live 检查 |
| 图形绘制错误/遮挡错误 | 无自动检查；靠人眼与静帧抽查 |
| 动作连续性/闪烁/跳变 | 无自动检查；M8 人工抽关键帧与 pause frame |
| 画面单调/镜头重复/动效套路化 | **无检测、无 rubric、无记录**；没有 VLM 审片记录；`docs/11` QA 是“工具检查+静帧” |
| 旁白与画面匹配 | 人核对（每个 shot 绑定一句台词）；无自动语义匹配检查 |
| 版本比较 | 无视觉回归（无基线截图 diff、无 SSIM 看门） |
| 模型能力 vs 使用 | 模型**能**看图片（本轮实测 `read` 附图），但项目工作流没有把“看片”做成可复用的评审步骤；也没有反驳/打分/证据要求 |

**实际缺陷**：`contact-sheet-2fps.jpg` 暴露的“13 镜同版式、重心全居中、淡入动效套路”没有任何自动或模型评审在项目内被记录为问题——因为检查列表里根本没有这一项。
**原因**：现有 QA 只围绕“不犯错”（不错字、不重叠、不丢标签、合规），不围绕“好与不好”；缺视觉评审角色、rubric、证据和红队测试。
**优先级**：**P0**（这是本轮建设最重要、性价比最高的一环）。

---

## 3. 评分汇总（能力视角，不是对片子的否定）

| 维度 | 等级 | 一句话判断 | 建设优先级 |
|---|---|---|---|
| 动画导演 | L1 | 能把信息讲清，但只有一套视觉公式，无多方向与叙事引导 | P0 |
| 视觉设计 | L2 | 规范一致、语义色好；构图/层次/材质/空间手段薄 | P1 |
| 动画技法 | L1.5 | 确定性好但缓动 2 种、95 处淡入、无物理/形变/编排 | P0 |
| 镜头语言 | L1 | 13 镜同中心、只轻推；无摇移/视差/转场/长镜头 | P0 |
| 动画工程 | L3 | 可复现、可渲染、发布事务安全；但检查只覆盖正确性 | P2 |
| 视觉审查 | L1 | 无 rubric、无 VLM 审片、无视觉回归、无重复检测 | P0 |

**根因**：
1. **没有“生成→看得见→评价→改”的闭环**：只有“生成→正确性检查→交付”。模型视觉能力存在但未进入工作流。
2. **技能知识没有执行面**：`animation-principles` 里已经写了 12 原则、cubic-bezier 数值、stagger/anticipation 规则，但项目 `core.js` 只有 2 个缓动；说明“知道”不等于“用到”。
3. **模板惯性**：没有要求多方向、没有多样性约束，模型/人自然复用已成功的那一套版式。
4. **工具接口窄**：故事板只描述 `cx,cy,k`，渲染层只有 `withCamera` 缩放；想设计摇移/视差/连续镜头，数据结构先不支持。
5. **缺可复用创作资产与技师库**：每个项目手工写 primitives；没有经过验证的“运动配方/视觉技法/组件库”。

---

## 4. 由审计直接导出的建设需求（对应后续各交付物）

| 审计发现 | 对应建设方向 | 交付文档 |
|---|---|---|
| 只有一套视觉公式/无多方向 | 强制多方向创意 + 导演评审 gate + 多样性检测 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-production-workflow.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md` |
| 镜头语言/运动语汇弱 | 扩展 storyboard/camera 数据模型、引入运动技法库（缓动、预备、跟随、弧线、视差、转场） | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-knowledge-map.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-production-workflow.md` |
| 视觉审查 L1 | 双轨 QA：自动度量 + VLM/独立 Reviewer 审片 + 人工终验 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\visual-quality-assurance.md` |
| 检查脚本项目专属 | 抽成 `animation-lab/tools` 可复用工具 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\local-deployment-plan.md` |
| 知识在 skill 里但未被执行 | 知识分层 + 经验沉淀（快/慢循环）+ 基准回归 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-knowledge-system.md`、`C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\...` |
| 工程 L3 已够用 | 保持现有栈，不引入大框架；只在需要时加 three.js/可选引擎 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\research\animation-toolchain-comparison.md` |
