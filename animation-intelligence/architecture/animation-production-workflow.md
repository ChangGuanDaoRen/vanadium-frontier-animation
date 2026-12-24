# 动画制作工作流设计（Stage 1–9 + 质量门禁）

- 日期：2026-12-24
- 原则：**顺序由代码/检查强制，判断由模型/人负责**（LangChain Design Agent 经验：把“storyboard→animatic→production”顺序写进代码而非只写提示；把“选哪个方向/好不好看”留给判断）。
- 对应角色见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\animation-agent-architecture.md`；审查工具见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\visual-quality-assurance.md`；基准评分见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\benchmarks\animation-capability-benchmark.md`。

---

## 0. 总览

```text
S1 Content Analysis ─► S2 Creative Direction (≥2 真方向) ─► [GATE 1: 人批准方向]
   ─► S3 Storyboard ─► S4 Animatic ─► [GATE 2: 节奏/信息顺序通过]
   ─► S5 Asset Production ─► S6 Animation Production
   ─► S7 Visual Review（自动指标→隔离 VLM Reviewer→(必要)人）
   ─► [GATE 3: 无阻断问题] ─► S8 Iteration（根因/跨镜检查）──► 回到 S6/S3（按问题类型）
   ─► S9 Final Render & Delivery ─► [GATE 4: 契约/探针/人工终验]
   ─► 复盘：lessons 候选（进 Knowledge/ Memory）
```

- **单镜先验**：进入整片制作前，先对 S2 的每个候选方向做 1–2 张“方向样帧/风格帧”；未定方向不要写大量场景代码。
- **小循环**：S6↔S7 针对单镜/单事件（分钟级）；S3↔S4 针对结构；S2 只应在 GATE 1 前迭代。
- 所有工件存放在项目目录 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<project>\`（后续创建）下，带阶段编号；每次改稿不覆盖旧版，用 `vNN`。

---

## Stage 1 — Content Analysis（内容分析）

| 项 | 规范 |
|---|---|
| 输入 | 用户 brief / 原始文本（或课堂主题）；受众（如“大学化学课堂后排”）；时长上限；屏幕与播放条件；可用数据源 |
| 活动 | 提炼**一句核心信息**；列出必须准确的知识点/数据与来源（笔记/论文走 Zotero 或证据台账）；确定“看后应能复述什么”；标注风险（不可外推、示意边界）；判断适合动态的原因（过程/尺度/对比/因果） |
| 输出文件 | `01-brief.md`：核心信息（1 句）、受众、时长、必须出现的事实（含来源）、禁区（不可说的话/不可越过的科学边界）、成功标准（3–5 条可验收）、约束（技术/资源/成本） |
| 完成判据 | 任何后续镜头都能追溯到一个“必须出现的事实/核心信息”；无未决的来源争议 |
| 退出条件 | brief 中目标/受众/时长不清 → 向用户提问（仅这类缺失才可问） |

## Stage 2 — Creative Direction（创意方向）

| 项 | 规范 |
|---|---|
| 输入 | `01-brief.md`；参考案例 1–2 个（来自 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\references\cases`，不要模仿具体角色/构图）；本机技术边界 |
| 活动 | 至少产出 **2 个实质不同的视觉方向**（不是换色/换字体）：① 各自的主题依据与核心隐喻；② 风格（材质/线/色/光/纸或屏）；③ 构图策略（主体位置/留白/张力）；④ 色彩系统（语义 + 主色 ≤4）；⑤ 运动语言（缓动/节奏/主动作 vs 次级）；⑥ 镜头语言（景别变化/运动/转场）；⑦ 每方向 1–2 张 `style-frame.png` 样帧（用实际代码渲染，非文字描述）；⑧ 适配度与风险（是否易套路/是否可读/是否难做） |
| 输出文件 | `02-directions.md`（每方向一表 + 样帧路径）；推荐 1 个与理由 |
| 门禁 GATE 1 | 方向 ≥2 且视觉指纹不同（不是同版式换色）；样帧可读且演示核心信息；用户/审批人选定或默认采用推荐方向；选定的方向写入 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\projects\<proj>\DIRECTION_FROZEN.md` |
| 失败处理 | 只 1 个方向 / 样帧不可读 / 两方向指纹相同 → 退回重做；不得直接进入 S3 |

## Stage 3 — Storyboard（分镜）

| 项 | 规范 |
|---|---|
| 输入 | `01-brief.md` + 选定方向 + 旁白脚本与真实时长（音频优先，时间轴准确） |
| 活动 | 一镜一主信息；每镜字段见 §1；镜头时长由旁白/阅读时间决定；先做**事件表**（什么时刻谁出现/变化）；设计景别/相机/转场；标出跨镜延续对象；**每镜只允许一个主动作** |
| 输出文件 | `04-storyboard.json`（扩展自现有 `storyboard.json` 思路）+ `04-storyboard.md`（人读表）+ `04-events.json`（事件绝对秒/帧） |
| 完成判据 | 每句旁白至少对应一个画面事件；每镜有明确 viewer takeaway；无“纯装饰镜”；镜头时长与旁白对齐；检查脚本通过 |
| 门禁 GATE 2 | 结构完整性（覆盖率/边界/时长/旁白映射）+ 人/评审 rapid read（2 fps 草图序列）通过 |

### §1 storyboard 推荐字段（本机数据模型扩展）

```jsonc
{
  "shot_id": "S03",
  "start_sec": 10.2, "end_sec": 16.4,
  "framing": "macro->membrane-cross-section",   // 景别/视角
  "main_action": "ions approach membrane and are rejected",
  "secondary": ["proton flux streams through"],
  "camera": { "mode": "push|pan|tilt|orbit|path|static", "from": {"cx":960,"cy":540,"k":1.0,"rot":0}, "to": {"...": "..."}, "ease": "inout-cubic", "path": [[x,y],...]? },
  "events": [ {"at": 0.3, "type": "enter", "what": "title", "ease": "out-cubic"} ],
  "transition_out": "cut|dissolve|match-shape|wipe",
  "narration_line_id": "L03",
  "assets": ["ionField", "membrane-slab"],
  "layout_claims": ["s03-title", "s03-membrane"]
}
```

> 现有项目数据只有 `camera.from/to` 的 `cx,cy,k`——这是 2.4 节“镜头语言 L1”的直接原因；新 schema 至少加入 `mode/rot/path/ease/transition_out`。

## Stage 4 — Animatic（动态分镜）

| 项 | 规范 |
|---|---|
| 输入 | storyboard + 旁白时间轴（真实时长 WAV / 字幕）；不要求最终美术 |
| 活动 | 用分镜草图/色块按真实时间播放：检查节奏、信息顺序、镜头长度、衔接、旁白同步、重复感；2 fps 联系表 + 关键转场帧；可先用低分辨率 960×540 渲染 |
| 输出文件 | `05-animatic.mp4`（粗剪）+ `05-animatic-review.md`（时长、事件点、发现的问题与修改项）+ `05-animatic-metrics.json` |
| 完成判据 | 逐句旁白在对应画面事件出现时进入；无观众来不及读/过长的镜头；相邻镜无同构图指纹（除刻意重复）；总时长在预算内 |
| 失败处理 | 节奏/映射问题退回 S3；不允许带着排队的问题进入制作 |

## Stage 5 — Asset Production（资产制作）

| 项 | 规范 |
|---|---|
| 输入 | 冻结 direction/style-spec、storyboard、资产清单 |
| 活动 | 建**可复用**图元与风格规范件：色表/字体与字号等级/线宽/圆角/箭头/图元（离子、膜、电极、管道、表盘、图表基类）；能程序化生成的用参数化函数；每个资产记录名字、用途、允许的语义色；若用外部素材须记录来源与许可（并遵守项目“零外部资源”类约束时另行说明） |
| 输出文件 | `style-spec.md`（冻结）；`assets\`（代码模块/纹理/几何定义）；`06-assets.md` 清单与可复现性说明 |
| 完成判据 | 每个图元只有一个真源；改一处全片生效；资产不使用未授权的图片/字体/音频；离线可渲染 |
| 失败处理 | 资产风格/比例冲突 → 在 style-spec 里定规则并回改样例 |

## Stage 6 — Animation Production（正式制作）

| 项 | 规范 |
|---|---|
| 输入 | 冻结的 storyboard/style-spec/motion-spec + 资产 |
| 活动 | 实现 `draw(frame)` 纯函数；每镜按事件表实现，先单帧关键姿态校验再全片；按镜头/事件提交小步改动；每个主动作配缓动/预备/跟随参数（来自 motion 配方）；同时写 `motion-spec` 数据（不是只藏在代码里）；每镜完成即跑单镜检查（layout/边界/无空帧/时长） |
| 输出文件 | 可运行 HTML/源码、`07-motion-spec.json`、每镜单帧样张（起/中/止/转场）、`render` 脚本 |
| 完成判据 | `draw(frame)` 确定性；所有帧可复现；单镜关键帧自查通过；性能预算内（1080p 逐帧总时间参考：≤ 10 分钟/90 s 片） |
| 失败处理 | 某镜在实现时发现无法按 storyboard 达成 → 回 S3 改分镜，不默默降级 |

## Stage 7 — Visual Review（双轨视觉审查）

详见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\architecture\visual-quality-assurance.md`。执行顺序固定：

1. **机器先行**（分钟级、零模型成本）：契约/帧数/色彩/布局边界/文字碰撞/OCR/空帧/冻结/闪烁/差分突变/帧连续性/指标；覆盖**每镜开始、中段、结束与转场**。
2. **AI 独立审片**：只向隔离 Reviewer 提供 brief、storyboard（及旁白文本）、2 fps 联系表 + 8–12 张全分辨率关键帧 + 指标摘要；不给实现代码与作者解释；输出 `review-NN.md`（见模板 §3）。
3. （门禁或抽样）**人工审片**：集中看方向/审美/表达/关键镜头，不替 Agent 找低级错误。

| 项 | 规范 |
|---|---|
| 输出 | `reports\review-vNN.md`（合并机器+AI+人工结果）、`reports\issues-vNN.json`（可解析：id, shot, frame, category, severity, evidence, cause, direction, status） |
| 判据 | 无 blocker/critical 未解决；major 有处理结论（已修/接受并说明）；所有 issue 有证据 |
| 失败处理 | 任一 blocker/critical → 停；回 S6 或 S3 |

## Stage 8 — Iteration（迭代）

| 项 | 规范 |
|---|---|
| 输入 | `issues-vNN.json` + review |
| 活动 | ① 逐条定位到镜头/帧/元素；② **根因分析**（不是只改一处）：例如“淡入太一致” → 查所有镜的 reveal 都是 `rv`，给出通用修法（新增 3 种出场配方并改全片）；③ **同类扫描**：搜其它镜头是否存在相同模式（全片列出受影响镜头）；④ 修改后重跑机器检查 + 重新评审（同一 Reviewer 角色/新上下文），比对前后指标/帧；⑤ 更新 `lessons-candidates.md`（1–5 条，带证据） |
| 输出 | 新版产物 + `reports\change-log-vNN.md`（问题→改动→验证） |
| 判据 | 目标问题关闭（用帧/指标证明）；未引入新的 blocker；回归集通过 |
| 失败处理 | 同一问题两次修不好 → 上升为方向/技能问题（回 S2 或在维护会话更新技能/知识） |

## Stage 9 — Final Render & Delivery（终渲与交付）

| 项 | 规范 |
|---|---|
| 输入 | 通过审查的最终代码/素材 + 旁白/字幕 |
| 活动 | 逐帧渲染到临时目录→FFmpeg 编码→**提升前强制探针**（1920×1080/30fps/帧数/时长/编码/pix_fmt/yuv420p/BT.709 四色标签/AAC 48 kHz mono/faststart）；封包/清单校验（事务化，不覆盖已有）；保留旧版；清理 temp；写交付说明 |
| 输出 | 成片 MP4、HTML 母版、WAV/SRT、ZIP/清单、最终哈希 |
| 门禁 GATE 4 | 自动检查 0 fail + 人工终验签字（简表：看过成片、后排可读、声音可听、内容准确） |
| 失败处理 | 探针/契约失败 → 删候选、保留旧版；人工终验发现内容问题 → 按 Stage 1/3 回修（记 version） |

---

## §2 质量门禁表（可直接做成检查脚本）

| Gate | 强制条件（代码检查） | 判断条件（人/模型） | 未通过动作 |
|---|---|---|---|
| G1 方向 | ≥2 个方向且样帧指纹差异≥阈值；`DIRECTION_FROZEN.md` 存在 | 方向是否有效、是否值得投入 | 退回 S2；不写正式场景 |
| G2 分镜/Animatic | storyboard schema 完整；每句旁白映射 1 事件；时长和总帧匹配；animatic 文件存在且可抽帧 | 节奏/信息顺序是否成立 | 退回 S3 |
| G3 审片 | 机器 0 阻断；Reviewer `blocker=0, critical=0`；issues 均带 frame/evidence | 人工抽验接受 | 退回 S6/S3 |
| G4 终渲 | 探针全通过；资产零未授权；哈希/清单；无未清理 temp | 人工终验（投影/音响/语义） | 不发布 |

## §3 评审报告模板（`review-NN.md`）

```markdown
# Review NN — <产品/版本>  Reviewer: <隔离模型/人>  日期:
总体结论: PASS | PASS_WITH_MAJOR | FAIL
评分: 创意与表达 x/20 · 构图层次 x/15 · 动作自然 x/20 · 镜头空间 x/15 · 准确性连续 x/15 · 多样性 x/10 · 技术 x/5

| ID | 镜头/时间 | 类别 | 严重度 | 现象（可观察） | 证据（帧号/图/指标） | 可能原因 | 改进方向 | 影响叙事? |
|---|---|---|---|---|---|---|---|---|
| R-01 | S04 00:17.2 | 构图/层次 | major | 主体仅占画面高度 18%，三行文字与主体同亮度… | frame 516; coverage=0.11 | … | … | 否 |

必须修复（blocker/critical）: …
建议（major/minor）: …
机器指标摘要: (粘贴 metrics JSON 关键项)
不确定/无法从抽帧判断（需人看）: …
```

## §4 文件命名与版本

- 阶段工件：`01-brief.md` / `02-directions.md` / `03-style-spec.md` / `04-storyboard.*` / `05-animatic.*` / `06-assets.md` / `07-motion-spec.json` / `08-review-*.md` / `reports/` / `dist/`。
- 修订：`v01 → v02`；旧版不删；`DIRECTION_FROZEN.md`、`style-spec.md` 只在 GATE 显式放行时改。
- 命令引用（未来，需 P1 实现）：`python tools\check_contract.py <project>`、`node tools\capture_frames.mjs ...`、`python tools\generate_review_packet.py ...`；具体见 `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\animation-intelligence\implementation\local-deployment-plan.md`。

## §5 从现有 vanadium 项目直接继承的做法（避免重复造轮子）

- 证据台账 + 来源核验（`C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\check_evidence.py` 思想）→ 迁移到 Content Analysis 与科学可视化技能。
- 旁白真实时长决定时间轴 + 帧取整用绝对秒（避免累计误差）→ 保留为 Storyboard/Animatic 规则。
- 纯函数 `draw(frame)` + 确定性随机 + 单文件 HTML 零外部资源 → 继续作为默认引擎约定。
- 预先写检查（layout claims、资产零外部、探针、色彩标签、事务化发布）→ 抽成 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\tools\` 可复用版本。
- 已有 13 镜式“硬切共享世界语汇”是可选风格，不是唯一；新工作流在 G2 明确检查“镜头多样性”和“是否全片只有一种构图重心”。
