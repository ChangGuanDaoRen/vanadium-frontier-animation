# 优秀动画案例研究：范围、已核实来源与待拆解清单（诚实状态）

- 日期：2026-12-24
- **状态声明（必须先读）**：本阶段**没有**完成“30–50 个案例逐片深度拆解”。原因：
  1. 本机 Agent 不能原生观看/聆听视频（只能读抽帧/文本，见 `local-environment-inventory.md`），逐案例“观看并分析镜头/动作/转场”需要人工或后续抽帧流程；
  2. 禁止虚构案例、链接、制作说明与许可信息；未真正打开/核实的内容不得写成“已分析”。
- 因此本轮交付的是：**① 已实际访问并核实可用的高可信来源门户（下表）；② 案例拆解的统一字段与证据要求；③ 30–50 个案例的选片计划（P2/P4 实施，先 10–15 个 → 30–50 个）。**
- 已做的轻量证据记录：本轮实际查看了 `vanadium-frontier-animation` 自己的 13 张静帧 + 2 fps 联系表（自有作品，作为反面/基数案例，见 `current-animation-capability-audit.md`）；查询了 LangChain Design Agent 官方博客对其演示片/流程的自述（见 `references.md` §5，仅采信其官方描述，未亲眼观片）。

## 1. 已核实的专业来源门户（2026-12-24 实际访问）

| 门户 | URL | 覆盖类型 | 能提供什么 | 证据级别 |
|---|---|---|---|---|
| 3Blue1Brown 官网 | `https://www.3blue1brown.com/`（HTTP 200，官方站） | 数学/科学解释动画 | 成片集与视觉语言（Manim 生态代表）；可逐片抽帧分析 | 官方门户，已访问 |
| Manim Community Example Gallery | `https://docs.manim.community/en/stable/examples.html`（ManimCE v0.22.1，HTTP 200，官方文档，41,434 chars） | 科学/数学程序化动画 | “best practice code snippets”+成片示例：可直接对照代码与画面学技法 | 官方文档，已访问 |
| Blender Studio Films | `https://studio.blender.org/films/`（HTTP 200，官方，2,828 chars） | 电影化 2D/3D 动画、开源制作资产 | Open Movies 成片 + 制作文件/资产/幕后（可研究完整制作流程） | 官方门户，已访问 |
| NASA Scientific Visualization Studio (SVS) | `https://svs.gsfc.nasa.gov/`（HTTP 200，官方，9,500 chars） | 科学可视化/数据可视化动画 | 科学可视化成片与数据/说明；可研究“数据→画面”的准确性 | 官方门户，已访问 |
| Bartosz Ciechanowski | `https://ciechanow.ski/`（HTTP 200，官方，94,808 chars，含 Moon 等文章） | 交互式科学解释/机械与物理可视化 | 用交互 + 图解讲机制的范式（机械/天文/相机等）；可学互动视觉叙事 | 个人官方站，已访问 |
| Explorable Explanations | `https://explorabl.es/`（HTTP 200，官方，557 chars） | 概念互动解释/教育动画式页面 | 探索式解释的案例集合 | 门户，已访问 |
| Distill | `https://distill.pub/`（HTTP 200，官方，7,561 chars） | 机器学习科学可视化/交互文章 | 图表/交互/叙事一体化的科学表达标杆 | 官方期刊站，已访问 |
| Information is Beautiful | `https://informationisbeautiful.net/`（HTTP 200，官方，93 chars） | 信息设计/数据可视化 | 信息图与数据叙事设计案例 | 门户，已访问 |
| Material Design 3 – Motion | `https://m3.material.io/styles/motion/overview`（HTTP 200；正文提取为 0 字符，需浏览器阅读） | 产品/UI 动效 | 缓动/时长/过渡的产品动效规范 | 官方站可达；正文未读→**待读** |
| Kurzgesagt 官方 | `https://www.kurzgesagt.org/`（HTTP 200，官方，1,461 chars） | 科普动画/电影化 2D | 科普动画风格与视觉叙事（成片需另行获取/抽帧） | 官方门户，已访问 |
| Blender 官网项目页 | `https://www.blender.org/about/projects/` | 3D 动画/开源电影 | Open Movie 项目总览 | 本轮抓取报错，未核实正文→**待访问** |

> 以上只证明“门户存在且可访问”；每个具体作品仍须在拆解时核实“官方视频+官方制作说明/教程/源码”。

## 2. 案例拆解字段（每个案例一份 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\references\cases\<slug>.md`，与任务要求对齐）

```yaml
id: case-001
title: <作品名>
source_url: <官方成片页/官方频道链接>
making_of_url: <官方制作说明/教程/源码/论坛帖；没有则写“无官方制作说明”>
type: 科普动画 | 科学可视化 | 工业动画 | 机械动画 | 产品演示 | 电影化二维 | 2.5D | 3D科学 | 数据可视化 | 信息设计
verified_at: YYYY-MM-DD      # 实际打开日期
watched: true|false          # 是否实际抽帧/观看过；false 不得写镜头细节结论
license_or_usage: <仅记录观察/学习，不复制素材>
```

正文固定段（每段必须对应可见/可查证据，禁止凭印象）：
1. 视觉风格（材质/线/色/字/光；截图帧号）
2. 镜头语言（景别/机位/运动/转场；帧时间）
3. 构图方式（主体位置/占比/层级/留白）
4. 动作设计（预备/跟随/缓动/次级/物理）
5. 转场/空间表达
6. 视觉叙事（信息顺序/注意力/认知负荷）
7. 可迁移的创作方法（写成可执行规则候选，进 knowledge `pending`）
8. **不适合机械模仿的部分**（题材依赖、成本/技术依赖、文化符号等）

## 3. 30–50 个案例选片计划（P2 先 10–15，P4 补足）

| 类型 | 目标数量 | 候选来源（已核实门户内选片） | 选片硬条件 |
|---|---:|---|---|
| 科普动画 | 5–7 | Kurzgesagt、3Blue1Brown、Explorable Explanations | 有官方成片 + 官方制作/说明资料 |
| 科学可视化 | 5–7 | NASA SVS、Distill、ManimCE examples | 可取得对数据/机制的官方解释 |
| 机械/工业动画 | 4–6 | 官方产品/工程说明动画、Blender Studio 机械类作品、Bartosz 机械文 | 有结构/运动逻辑官方说明 |
| 产品演示动画 | 3–5 | Material Design Motion（UI）、官方产品片 | 有官方设计规范/制作文章 |
| 电影化二维/2.5D | 4–6 | Blender Open Movies（2D/2.5D 类）、Kurzgesagt 长片 | 有官方幕后/制作 breakdown |
| 3D 科学动画 | 3–5 | NASA SVS 3D、Blender Studio | 能确认哪些是科学数据驱动/哪些是艺术处理 |
| 数据可视化/信息设计 | 4–6 | Distill、Information is Beautiful、NASA SVS | 有数据源/注释/设计说明 |
| 合计 | **30–50** | — | 每条必须 `watched: true` 或明确 `false` 并只写门户级观察 |

## 4. 与本轮其他文档的关系

- 结论层面：目前能下的判断只来自**已实际查看的自己的作品**与**已读官方文档/博客**（LangChain design-agent 的经验、Motion Canvas/Manim/Blender 官方能力说明）；不把未看过的名作当证据。
- 在 P2 计划里：案例库首批 10–15 个作为 `C:\Users\ChangGuanDaoRen\Desktop\animation-lab\references\cases\` 的交付物之一，先服务“2 个试点题”的方向参考；未完成前基准照跑，但人工评审需自行给出审美判断。
