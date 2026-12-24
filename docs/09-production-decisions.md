# 制作决策记录（用户委托按推荐方案）

- 日期：2026-12-24
- 决策方式：**用户委托按推荐方案决策**（`decision_source = user_delegated_recommendation`）
- 依据：用户 2026-12-24 总任务书 §0.1“本轮由用户委托根据推荐方案解决未决项目。以下决策按 `user_delegated_recommendation` 记录，不得再作为阻塞项要求用户逐项确认”。
- 说明：以下 D1–D4、D6、D7 不是用户此前逐项明确批准的选项；历史文档中“待确认”的记录保持原样，不回改成“用户已逐项批准”。D5 是用户 2026-12-23 直接决定（见 `docs/07-m3-tts-test.md`）。

## 1. 决策清单

| 编号 | 决策项 | 采用结果 | 记录方式 | 理由 |
|---|---|---|---|---|
| D1 | 样片主题 | 方向 A：膜的导电性（质子传导）与选择性（抑制钒离子交叉）权衡，锚定 2025 年 NPBI@HEP 一手研究 | user_delegated_recommendation | 证据链最完整：2 篇综述 + 1 篇一手研究论文，页码可定位；画面可视化程度高 |
| D2 | 时长 | 约 90 秒（文字估算 91.90 s，实际以 M4 音频为准） | user_delegated_recommendation | 13 句、323 汉字；3.7 字/秒估算落在 89–92 s 目标带 |
| D3 | 视觉方向 | 浅色教科书工程剖面 + 钒四价态固定颜色系统 | user_delegated_recommendation | 课堂投影可读性优先；浅色纸面 + 高对比墨色，色只表示氧化态 |
| D4 | 旁白 | 接受 v003 并作 L08 口语化最小修订 → **v004**，进入正式制作 | user_delegated_recommendation | 科学口径不变；L08 把“转引”置于句首，消除“3.6 Å 也是转引值”的歧义 |
| D5 | TTS 授权与预算 | 用户 2026-12-23 直接决定：Fish Audio 网页版免费额度、音色熊大（`2640063170`）、模型 S3 Pro、不充值、不用 API Key | 用户直接决定（`docs/07-m3-tts-test.md`） | 用户明确指定，不扩张 |
| D6 | 文件存放 | HTML、源码、JSON、文档、脚本、检查器进 Git；MP3、WAV、MP4、PNG 帧等大型文件不进 Git（保存在本机 `dist/`、`temp/`、`frames/`，均被 `.gitignore` 忽略） | user_delegated_recommendation | 避免大二进制进仓库；HTML 是正式交付物，必须可从中仓库取得 |
| D7 | 字幕与音乐 | 生成独立 SRT；MP4 不烧录字幕；不添加背景音乐；HTML 预览可选字幕开关 | user_delegated_recommendation | 课堂知识片以旁白为唯一音频主体；避免音乐干扰术语听辨与版权问题 |
| D8 | 课堂旁白节奏（M9） | 不换音色、不重生成、不调速、不用 `atempo`、不拉伸；只把句间停顿由 0.25 s×12 改为逐句 0.8–1.4 s（共 13.2 s，`data/pacing.json`）；片头/片尾各 0.8 s；镜头边界改为“从本句语音开始到下一句语音开始”（停顿期间保留上一镜头的画面）；预览字幕只在句子语音区间内显示 | user_delegated_recommendation | 免费层调速需付费（未点），后期变速被禁止；用停顿改善包含停顿的课堂呈现节奏（≈3.80 字/秒），同时如实保留原始语音 4.50 字/秒与六句超速事实 |

## 2. 实际采用的最终参数

| 项 | 值 |
|---|---|
| 脚本版本 | `v004`（`proposal_status = approved_via_user_delegation`，`decision_source = user_delegated_recommendation`，`decision_record = docs/09-production-decisions.md`） |
| 句数 / 汉字数 | 13 句 / 323 汉字（文字估算 87.30 s 语音 + 3.00 s 句间 + 1.60 s 片头尾 = 91.90 s；**仅估算**） |
| 旁白平台 | Fish Audio 网页版 `https://fish.audio/zh-CN/app/text-to-speech/` |
| 音色 / Voice ID | 熊大 / `2640063170` |
| 模型 | Fish Audio S3 Pro |
| 计费 | 网页版现有免费额度；不充值、不购买积分、不用 API Key、不切换付费方案 |
| 旁白母版 | 48 000 Hz、单声道、PCM s16le；原始 MP3 保留于 `temp/m4/raw/` |
| 画面 | 1920×1080，30 fps，Canvas 2D，单文件 HTML，无外部资源、无内嵌音频 |
| 视频 | H.264，`yuv420p`，`+faststart`，x264 CRF 18，preset medium；AAC 48 kHz 单声道 |
| 字幕 | 独立 SRT（`dist/vanadium-frontier-animation.srt`）；MP4 不烧录 |
| 音乐 | 无 |
| 钒四价态颜色 | V²⁺(II) `#6B4C9A`；V³⁺(III) `#2E7D5B`；VO²⁺(IV) `#2B6CB0`；VO₂⁺(V) `#D9A21B` |
| 纸面 / 墨色 | 底 `#F3EFE4`；墨 `#1E1C18`；交叉红 `#B23A2E`；质子青 `#1A6B7A` |
| 字体 | 本地系统字体：Microsoft YaHei / SimHei / sans-serif；不加载外部字体 |
| 语速约束 | 不改速、不 `atempo`、不拉伸、不为凑时长裁剪语句 |

## 3. v003 → v004 的唯一改动（L08 口播）

| 项 | v003 | v004 |
|---|---|---|
| L08 `tts_text` | 论文称，致密孔小于两种水合离子，尺寸为转引值；膜厚仅一点四微米。 | 转引的水合离子尺寸，都大于三点六埃的致密孔；膜厚仅一点四微米。 |

- 字数不变（28 汉字），估算时长不变（7.57 s），总字数 323、总估算 91.90 s 不变。
- 科学口径：3.6 Å 仍是 WAXS 推算的致密区孔尺寸（本文数据）；水合钒离子 >8.1 Å、水合质子 4.12 Å 仍是论文转引值；1.4 µm 仍是 NPBI@HEP 膜厚；不暗示原研究直接测得水合离子尺寸。
- `display_text` / `subtitle_text` 未变（已分别标注“（WAXS 推算）”与“（转引）”）。
- 同步：`data/script.json`、`docs/05-narration-script.md`、`docs/06-m2-review.md`（§19）、`tools/check_script.py`。

## 4. 后续如果改变选择

- 任何改变科学含义、证据引用或数字的改动：升 `script_version`（v004 → v005），同步 `data/script.json`、`docs/05-narration-script.md`、`docs/06-m2-review.md`、`tools/check_script.py`，重跑 `python tools/check_script.py` 与 `python tools/check_evidence.py`，并在本文追加“变更记录”。
- 任何改变 TTS 参数（音色、模型、平台、计费）的决定：必须重新征得用户明确授权（D5 是用户直接决定，不能由委托默认改变）。
- 任何改变交付范围（时长、视觉方向、字幕、音乐、文件存放）的决定：在本文新增 D8 起编号，写明 `decision_source` 与理由。
- 已生成的音频与已渲染的成片不覆盖：改名保留旧文件并在 QA 报告记录哈希。

## 5. 变更记录

| 日期 | 版本 | 变更 | 来源 |
|---|---|---|---|
| 2026-12-24 | v004 | L08 口语化（“转引的水合离子尺寸，都大于三点六埃的致密孔”）；`proposal_status` 改为 `approved_via_user_delegation` | 用户委托按推荐方案（本文件） |
| 2026-12-24 | pacing p1 | 新增 D8：逐句句间停顿 0.8–1.4 s（总 13.2 s），片头/片尾 0.8 s；新总长 86.532 s / 2596 帧；镜头边界前移到“下一句语音开始” | 用户委托按推荐方案（本文件） |
