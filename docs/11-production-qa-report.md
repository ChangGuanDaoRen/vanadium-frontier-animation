# 生产与质量审查报告（M8 交付）

- 日期：2026-12-24
- 项目：Vanadium Frontier Animation（全钒液流电池的膜 · 课堂投影动画）
- 仓库：`ChangGuanDaoRen/vanadium-frontier-animation`，分支 `main`
- 脚本版本：`v004`（`approved_via_user_delegation`）
- **最终状态：COMPLETE WITH WARNINGS**（全部交付物已生成并通过自动检查；存在 7 项已记录的警告/限制，见 §18）

## 1. 项目最终状态

| 交付物 | 状态 | 路径 |
|---|---|---|
| 单文件 HTML 动画母版（Canvas 2D，离线，无外部资源，无内嵌音频） | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\index.html` |
| 正式 MP4 成片（1920×1080 / 30 fps / H.264 yuv420p / AAC 48 kHz mono / faststart） | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\vanadium-frontier-animation.mp4` |
| 外部配音母版（48 kHz PCM s16le 单声道 WAV） | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\audio\vanadium_voiceover_48k_mono.wav` |
| 逐句 48 kHz WAV（13 条） | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\audio\lines\L01_48k.wav` … `L13_48k.wav` |
| 原始 MP3（熊大 / S3 Pro / 网页版） | 保留 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\temp\m4\raw\L01_a.mp3` … `L13_a.mp3` |
| 独立 SRT 字幕（不烧录） | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\vanadium-frontier-animation.srt` |
| 实际音频时间轴 | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\timeline.json` |
| 分镜数据 | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\storyboard.json` |
| 源码（可重建 index.html） | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\src\` + `tools\build-html.mjs` |
| 检查器 | 完成 | `tools\check_evidence.py`、`check_script.py`、`check_audio.py`、`check_timeline.py`、`check_storyboard.py`、`check_final_assets.py`、`asset-live-check.mjs`、`render-film.mjs` |
| 关键帧 / contact sheet | 完成 | `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\frames\contact-sheet-2fps.jpg`、`contact-sheet-1fps.jpg`、`keyframes\S01.jpg`–`S13.jpg`、`still-*.jpg`、`mp4_frame_41s.png` |
| 文档 | 完成 | `docs\00`–`docs\11`（含 `docs\09-production-decisions.md`、`docs\09-m4-audio-log.md`、`docs\10-storyboard-and-visual-direction.md`、本文件） |

说明：`dist/`、`temp/`、`frames/` 均被 `.gitignore` 忽略；MP4/WAV/MP3 不进 Git，HTML、源码、JSON、文档、脚本进 Git。未创建 GitHub Release。

## 2. 全部最终文件路径

仓库内（已提交）：
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\index.html`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\src\core.js`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\src\scenes.js`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\src\main.js`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\src\style.css`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\src\page.template.html`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\build-html.mjs`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\render-film.mjs`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\asset-live-check.mjs`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\check_evidence.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\check_script.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\check_audio.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\check_timeline.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\check_storyboard.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\check_final_assets.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\tools\build_audio.py`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\script.json`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\evidence.json`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\sources.json`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\pronunciation.json`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\timeline.json`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\data\storyboard.json`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\docs\09-production-decisions.md`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\docs\09-m4-audio-log.md`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\docs\10-storyboard-and-visual-direction.md`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\docs\11-production-qa-report.md`

本机生成（未进 Git）：
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\vanadium-frontier-animation.mp4`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\vanadium-frontier-animation.srt`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\audio\vanadium_voiceover_48k_mono.wav`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\audio\lines\L01_48k.wav … L13_48k.wav`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\SHA256SUMS.txt`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\temp\m4\raw\L01_a.mp3 … L13_a.mp3`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\temp\m4\selected\L01.mp3 … L13.mp3`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\frames\contact-sheet-2fps.jpg`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\frames\contact-sheet-1fps.jpg`
- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\frames\keyframes\S01.jpg … S13.jpg`

## 3. M4 正式配音记录

- 平台：Fish Audio 网页版 `https://fish.audio/zh-CN/app/text-to-speech/`；下载自「生成记录」页 `https://fish.audio/zh-CN/app/generation-history/`（TTS 页下载按钮弹推广框但未落盘，详见 `docs/09-m4-audio-log.md` §6）。
- 音色：熊大（Voice ID `2640063170`）；模型：Fish Audio S3 Pro；语速 1×（默认）；音量 0 dB；每句生成前在脚本中断言模型、音色与输入文本一致。
- 计费：网页版免费额度；开始时 7,925 积分，结束时 6,846 积分（13 句共消耗 1,079 积分）；未充值、未购买积分、未用 API Key。
- 每句独立输入 `tts_text`、独立生成；每句实际返回 1 条结果（本轮未出现双段）；原始 MP3 全部保留。
- 尝试把页面速度滑块调到 0.8× 时弹出付费框「解锁语速和音量调节」，未点击任何付费/升级按钮，全部按默认 1× 生成（这是语速警告的根因，见 §18）。
- 逐句记录（文本、积分前后、文件名、SHA-256、ffprobe、状态）见 `docs/09-m4-audio-log.md`。

## 4. 实际配音总时长

- 13 句语音实测之和：**71.732 s**（文字估算为 87.30 s，实测明显更快）
- 母版：片头 0.8 s + 语音 71.732 s + 句间 0.25 s × 12（3.0 s） + 片尾 0.8 s = **76.332 s**
- 视频：**2290 帧 @ 30 fps = 76.3333 s**（音频补齐到同长度，尾部静音）
- 未做 `atempo` / 变速 / 拉伸 / 裁剪；未做响度归一化（逐句 mean −16.7～−19.0 dB，峰值 −1.7～−3.4 dB，无削波）；无背景音乐。

## 5. 逐句配音统计

| 句 | 汉字数 | 实测时长(s) | 语速(字/s) | 起点(s) | 终点(s) | 起始帧 | 结束帧 | 积分前 | 积分后 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L01 | 16 | 3.709 | 4.31 | 0.800 | 4.509 | 24 | 135 | 7,925 | 7,871 |
| L02 | 17 | 3.997 | 4.25 | 4.759 | 8.756 | 143 | 263 | 7,871 | 7,814 |
| L03 | 20 | 5.016 | 3.99 | 9.006 | 14.022 | 270 | 421 | 7,814 | 7,748 |
| L04 | 29 | 6.505 | 4.46 | 14.272 | 20.776 | 428 | 623 | 7,748 | 7,649 |
| L05 | 24 | 5.329 | 4.50 | 21.026 | 26.355 | 631 | 791 | 7,649 | 7,568 |
| L06 | 21 | 5.799 | 3.62 | 26.605 | 32.404 | 798 | 972 | 7,568 | 7,491 |
| L07 | 23 | 5.616 | 4.10 | 32.654 | 38.271 | 980 | 1148 | 7,491 | 7,413 |
| L08 | 28 | 5.930 | 4.72 | 38.521 | 44.450 | 1156 | 1334 | 7,413 | 7,320 |
| L09 | 32 | 6.713 | 4.77 | 44.700 | 51.414 | 1341 | 1542 | 7,320 | 7,215 |
| L10 | 26 | 5.146 | 5.05 | 51.664 | 56.810 | 1550 | 1704 | 7,215 | 7,131 |
| L11 | 28 | 5.747 | 4.87 | 57.060 | 62.807 | 1712 | 1884 | 7,131 | 7,041 |
| L12 | 34 | 6.949 | 4.89 | 63.057 | 70.006 | 1892 | 2100 | 7,041 | 6,930 |
| L13 | 25 | 5.277 | 4.74 | 70.256 | 75.532 | 2108 | 2266 | 6,930 | 6,846 |
| **合计** | **323** | **71.732** | **4.50** | — | — | — | — | 7,925 | 6,846 |

## 6. 术语发音质检表

**未进行人工听检，也未运行 ASR**（本环境无音频输入、无 ASR，且未安装新依赖）。以下 17 个术语在 `data/pronunciation.json` 中保持 `pending_audio_test`；客观检查（时长、削波、静音、文件完整性）全部通过，但**不等于**发音正确。

| 术语 | 目标读法 | 状态 |
|---|---|---|
| VO₂⁺ | 五价钒离子 | pending_audio_test（未听检） |
| VO²⁺ | 四价钒酰离子 | pending_audio_test（未听检） |
| V³⁺ | 三价钒离子 | pending_audio_test（未听检） |
| V²⁺ | 二价钒离子 | pending_audio_test（未听检） |
| NPBI | 刚性含萘聚苯并咪唑 | pending_audio_test（未听检） |
| Nafion 212 | 纳菲昂二一二 | pending_audio_test（未听检） |
| Å | 埃 | pending_audio_test（未听检） |
| µm | 微米 | pending_audio_test（未听检） |
| WAXS | 宽角 X 射线散射 | pending_audio_test（未听检） |
| Ω·cm² | 欧姆平方厘米 | pending_audio_test（未听检） |
| mA/cm² | 毫安每平方厘米 | pending_audio_test（未听检） |
| cm²/h | 平方厘米每小时 | pending_audio_test（未听检） |
| CE | 库仑效率 | pending_audio_test（未听检） |
| EE | 能量效率 | pending_audio_test（未听检） |
| 2.28×10⁻⁷ | 二点二八乘十的负七次方 | pending_audio_test（未听检） |
| 1/264 | 二百六十四分之一 | pending_audio_test（未听检） |
| 1/5 | 五分之一 | pending_audio_test（未听检） |

## 7. 时间轴信息

- `data/timeline.json`：`script_version=v004`、`fps=30`、`sample_rate=48000`、`channels=1`
- 片头 0.8 s；句间 0.25 s；片尾 0.8 s；语音合计 71.7324 s；总时长 76.3324 s；视频 76.3333 s；总帧数 2290
- 帧取整规则：`frame = floor(sec * 30 + 0.5), computed from absolute seconds (no per-line accumulation)`（由绝对秒数一次取整，不逐句累计误差）
- 每句含 `line_id / script_version / start_sec / end_sec / duration_sec / start_frame / end_frame / audio_file`；实测时长逐条与 48 kHz WAV 帧数一致（容差 ≤2 ms）。

## 8. 分镜概述

13 句对应 13 个镜头（S01–S13），镜头边界取句间边界并覆盖全部 2290 帧（0–2290）。详见 `docs/10-storyboard-and-visual-direction.md` 与 `data/storyboard.json`。

| Shot | 句 | 帧区间 | 时间(s) | 相机 k | 画面目标 |
|---|---|---|---|---|---|
| S01 | L01 | 0–135 | 0.00–4.50 | 0.94→1.06 | 建立全钒液流电池系统：两个电解液储罐、电堆、管路与电解液循环；能量储存在钒电解液里 |
| S02 | L02 | 135–263 | 4.50–8.77 | 1.0→1.08 | 同一种钒靠氧化态变化储存和释放电能：四个价态构成循环，箭头表示充放电方向 |
| S03 | L03 | 263–421 | 8.77–14.03 | 1.0→1.08 | 明确正极液与负极液中的价态与物种：正极液 V(V)/V(IV)，负极液 V(III)/V(II) |
| S04 | L04 | 421–623 | 14.03–20.77 | 1.0→1.1 | 膜的三项功能：隔开正负极液、抑制钒离子交叉、让质子通过以维持电荷平衡 |
| S05 | L05 | 623–791 | 20.77–26.37 | 1.0→1.07 | 点明选择性（抑制钒离子交叉）与质子传导之间的权衡往往难以兼得，是趋势不是严格反比 |
| S06 | L06 | 791–972 | 26.37–32.40 | 1.0→1.08 | 引入 2025 年 NPBI 超薄多孔膜：刚性含萘聚苯并咪唑（NPBI），不泛化为普通 PBI |
| S07 | L07 | 972–1148 | 32.40–38.27 | 1.0→1.1 | 膜截面：蛋形大孔之间为致密结构；宽角 X 射线散射（WAXS）估算致密孔约 3.6 Å |
| S08 | L08 | 1148–1334 | 38.27–44.47 | 1.0→1.05 | 四个独立标注：致密孔约 3.6 Å（WAXS 推算）；水合钒离子 >8.1 Å（转引）；水合质子 4.12 Å（转引）；膜厚 1.4 µm |
| S09 | L09 | 1334–1542 | 44.47–51.40 | 1.0→1.08 | 作者解释：超薄膜厚度与较高亲水性有助于减轻小孔对质子传输的不利影响；标注为作者解释，与实测区分 |
| S10 | L10 | 1542–1704 | 51.40–56.80 | 1.0→1.05 | VO²⁺ 渗透率对比（对数坐标）：NPBI@HEP 2.28×10⁻⁷、Nafion 212 6.01×10⁻⁵ cm²/h，派生约 1/264；保留渗透池与 1.4 µm 条件 |
| S11 | L11 | 1704–1884 | 56.80–62.80 | 1.0→1.05 | 面积电阻对比（线性同尺度、零基线）：NPBI@HEP 0.015 Ω·cm²、Nafion 212 0.08 Ω·cm²，约 1/5；注明非质子电导率 |
| S12 | L12 | 1884–2100 | 62.80–70.00 | 1.0→1.07 | 单电池结果：200 mA/cm² 下 CE 98.57%、EE 81.72%、稳定循环 500 圈；不画成电堆或商业化装置 |
| S13 | L13 | 2100–2290 | 70.00–76.33 | 1.08→0.98 | 结论边界：这只是单电池结果；作者解释待验证；电堆和长期运行仍待检验 |

视觉系统：纸面 `#F3EFE4`、墨色 `#1E1C18`、价态四色固定（V²⁺ `#6B4C9A`、V³⁺ `#2E7D5B`、VO²⁺ `#2B6CB0`、VO₂⁺ `#D9A21B`）、交叉红 `#B23A2E`、质子青 `#1A6B7A`；图表/结构线使用墨色与中性灰，不用价态色表达其他变量。标题 96–112 px，正文 40–56 px，最小标签 32–36 px；全部本地系统字体（Microsoft YaHei / SimHei / sans-serif）。

## 9. HTML 独立性审计

- 技能静态扫描 `asset-audit.mjs`：**0 static hit(s)**（无 `<img>`、`<audio>`/`<video>`、外链 CSS/JS、`data:` URI、`url()`、`@import`、`@font-face`、`fetch(`/`XMLHttpRequest`、`new Image/Audio/FontFace`、动态 import、带扩展名的文件引用、长 base64 块）。
- 该脚本的 live 检查在 Windows `file://` 下会把页面自身的 `?render` 请求误记为外部请求（已知路径比较问题）；改用 `tools/asset-live-check.mjs` 在真实 Chrome 中加载 `index.html?render` 做同一检查：`requests=1, externalRequests=0, pageErrors=0`，`CLEAN`。
- HTML 内**不嵌入**任何音频（无 `<audio>`、无 data URI）；`window.draw(frame)` 为纯函数（同一 frame 两次 `toDataURL` 完全一致：`same:true`）。
- 契约：`window.draw(frame)`、`window.FRAMES=2290`、`window.FPS=30`、`window.CUES`（12 个镜头切点）、`window.LAYOUT`（每帧注册文字/关键对象框）。
- 预览 UI：播放/暂停（空格）、进度条、时间显示、单帧步进（←/→）、Home、全屏、字幕预览开关（DOM 叠加层，不进入 `draw()`，因此不烧录进视频）。
- 构建可复现：`node tools/build-html.mjs` 由 `src/` + `data/timeline.json` + `data/storyboard.json` + `data/script.json` 生成 57.6 KB 的 `index.html`。

## 10. 动画渲染参数

- 帧源：Chrome 159 headless（playwright-core 1.66.1）加载 `index.html?render`，逐帧调用 `window.draw(f)`，以 PNG 无损导出 1920×1080。
- 编码：ffmpeg 9.1 `libx264`，`-preset medium -crf 18 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709`，`-movflags +faststart`；2290 帧 @ 30 fps。
- 音频：AAC 48 000 Hz、单声道、192 kbps，来自 `dist/audio/vanadium_voiceover_48k_mono.wav`（PCM s16le 48 kHz mono）。
- 全流程脚本：`node tools/render-film.mjs`（约 5 分 05 秒）。未使用浏览器录屏。

## 11. MP4 FFprobe 输出

```json
{
    "streams": [
        {
            "index": 0,
            "codec_name": "h264",
            "codec_type": "video",
            "width": 1920,
            "height": 1080,
            "pix_fmt": "yuv420p",
            "color_range": "tv",
            "color_space": "bt709",
            "r_frame_rate": "30/1",
            "avg_frame_rate": "30/1",
            "bit_rate": "1718358"
        },
        {
            "index": 1,
            "codec_name": "aac",
            "codec_type": "audio",
            "sample_rate": "48000",
            "channels": 1,
            "channel_layout": "mono",
            "r_frame_rate": "0/0",
            "avg_frame_rate": "0/0",
            "bit_rate": "179726"
        }
    ],
    "format": {
        "duration": "76.333333",
        "size": "18196551",
        "bit_rate": "1907062"
    }
}
```

补充：`moov` 位于 `mdat` 之前（faststart 生效）；音频流时长 76.333 s；整段 mean −18.1 dB / max −1.7 dB；片头 0.5 s 与片尾 0.6 s 为静音（−91 dB）。

## 12. SRT 验收

- 文件：`dist/vanadium-frontier-animation.srt`，13 条字幕，时间码直接来自 `data/timeline.json` 的实测起止时间（`HH:MM:SS,mmm`）。
- 每条字幕文本等于 `subtitle_text`；每屏 1 行，每行 ≤28 个汉字；最短一条 3.709 s（≥1.0 s）；无重叠、无负时间、时间码合法（`tools/check_timeline.py` PASS）。
- MP4 不烧录字幕（字幕只在 HTML 预览以 DOM 叠加显示，可由复选框关闭）；无背景音乐。

## 13. 科学准确性审查

| 内容 | 成片/数据中的处理 | 结论 |
|---|---|---|
| V 价态 | VO₂⁺=V(V) 五价黄、VO²⁺=V(IV) 四价蓝、V³⁺=V(III) 三价绿、V²⁺=V(II) 二价紫（S02、S03 与 pronunciation.json） | 通过 |
| 电池原理 | 同一种钒靠氧化态变化储存和释放电能（S01–S02） | 通过 |
| 膜功能 | 隔开正负极液、抑制钒离子交叉、让质子通过维持电荷平衡；画面不表现膜阻断一切（S04） | 通过 |
| 权衡 | “往往难以兼得”，标注“趋势示意，不是严格反比例曲线”（S05） | 通过 |
| NPBI | 始终用全称“刚性含萘聚苯并咪唑（NPBI）”，不泛化普通 PBI（S06） | 通过 |
| 3.6 Å | WAXS 推算的致密孔尺寸，标注“孔径 ≈ 3.6 Å（WAXS 推算）”（S07/S08） | 通过 |
| >8.1 Å / 4.12 Å | 分别标“（转引）”，底部注明“水合离子尺寸为论文转引值”（S08） | 通过 |
| 1.4 µm | NPBI@HEP 膜厚（S08/S09） | 通过 |
| 超薄 + 亲水性 | 标注“作者解释（非直接观测）”，虚线框与实测区分（S09） | 通过 |
| 2.28×10⁻⁷ / 6.01×10⁻⁵ | 对数坐标（标注 logarithmic scale）两条柱，保留渗透池、VO²⁺、1.4 µm 条件（S10） | 通过 |
| 约 1/264 | 标注“派生值”（S10；`data/script.json` L10 derived_values 263.596） | 通过 |
| 0.015 / 0.08 Ω·cm² | 线性同尺度、零基线；“面积电阻，不是质子电导率”（S11） | 通过 |
| CE/EE/500 圈 | 单电池 · 200 mA/cm² 条件下 98.57% / 81.72% / 500 圈（S12） | 通过 |
| 单电池不外推 | 标题“单电池结果 ≠ 电堆”，灰色“电堆（未验证）”“长期运行（未验证）”（S13） | 通过 |
| 示意图标注 | S01/S03/S04/S06/S07/S09/S12/S13 “示意图，非严格比例”；S08 “示意图，不按比例” | 通过 |

## 14. 视觉 contact sheet 与逐镜头静帧

- `frames/contact-sheet-2fps.jpg`（153 帧，每 0.5 s 一帧，拼图）；`frames/contact-sheet-1fps.jpg`（76 帧）；`frames/keyframes/S01.jpg`–`S13.jpg`（每镜头动作拍 1920×1080 静帧）；`frames/still-*.jpg`（修订过程静帧）；`frames/mp4_frame_41s.png`（从成片抽帧核对）。
- 两轮目视检查（2 fps contact sheet + 逐镜头静帧）发现并已修复的问题：
  1. S02 电子标记与“四价”标签重叠、充/放电标签左右对调 → 电子半径内收、标签互换；
  2. S01 底部管线压住“正极液/负极液”标签 → 管线改走外侧 y=958；
  3. S03 离子粒子溢出罐体边界 → 罐体裁剪；
  4. S04 钒离子画进膜内、颜色不分正负极 → 限制在膜外并用对应极液颜色；
  5. S04/S05/S06/S07/S08/S09/S10/S11/S12/S13 标题在放大时贴边/被裁 → 相机 cy 固定 540、k≤1.10，标题 y≥116、底部标注移到 y≈1004；
  6. S08 第一列标题溢出卡片 → 该列标题字号 38；
  7. S09 “作者解释（非直接观测）”右对齐缺失导致被右边缘裁切 → 加右对齐；
  8. S10 对数轴刻度显示为“10-7”而非上标 → 改用上标字符 10⁻⁷…10⁻⁴，单位移位避免与刻度重叠；
  9. S12 能量效率示意曲线画成下降趋势（与“稳定循环 500 圈”矛盾）→ 改为快速上升后稳定平台；
  10. S13 长期运行图标与“正极液”标签重叠、右罐液体未绘制（裁剪路径错误）→ 图标下移、两罐分别裁剪；
  11. S05 虚线箭头穿过“往往/难以兼得” → 上下移开；
  12. 质子青 `#1F7A8C` 对纸面 4.33:1（小字偏低）→ 调深为 `#1A6B7A`（5.33:1）。
- 颜色语义检查：`data/storyboard.json.colors` 与 `src/core.js` 一致；价态色仅用于价态节点/粒子/电解液与图例，图表柱与坐标轴用墨色/中性灰。
- 后排可读性：标题 96–112 px、正文 40–56 px、最小标签 32–36 px（无 <32 px 文本）；墨色对纸面对比度 14.81:1，墨软 8.19:1，白字对 V²⁺/V³⁺/VO²⁺ 为 6.72/5.00/5.42:1，墨字对 VO₂⁺ 7.40:1，转引红 5.17:1，质子青 5.33:1；`layout-check.mjs --every 0.1` 在 764 个采样帧上 **CLEAN**（无文字碰撞）。

## 15. 自动检查器运行结果（2026-12-24 实际运行，均 exit 0）

```text
$ python tools/check_evidence.py
PASS  sources=4 sources_full_text_verified=3 evidence_total=13 verified_total=12 pending_total=0 rejected_total=1 claim_referenced_verified=12 usable_for_content=12 unused_verified=0 rejected_excluded=1 missing_source=0 missing_page=0 missing_original_context=0 missing_unit=0 missing_conditions=0 invalid_schema=0 duplicate_source_ids=0 duplicate_evidence_ids=0 doi_errors=0 rejected_missing_reason=0 content_brief_refs=12 content_brief_claims=8 content_brief_ref_violations=0 chemistry_mapping_errors=0

$ python tools/check_script.py
PASS  script_version=v004 lines=13 total_chars=323 factual_lines=13 factual_lines_with_evidence=13 evidence_coverage=100% unique_evidence_ids=10 formula_errors=0 unit_errors=0 derived_value_errors=0 specific_rule_errors=0 invalid_evidence_refs=0 rejected_evidence_refs=0 pending_evidence_refs=0 evidence_not_in_content_brief=0 subtitle_errors=0 estimated_speech_duration=87.30s estimated_total_duration=91.90s duration_budget=PASS duration_target_89_92=PASS

$ python tools/check_audio.py
PASS  lines=13 raw_mp3=13 selected_mp3=13 line_wav=13 format_errors=0 duration_mismatch=0 hash_missing=0 master=present master_sec=76.33333333333333

$ python tools/check_timeline.py
PASS  script_version=v004 lines=13 total_sec=76.3324 total_frames=2290 fps=30 srt=present srt_cues=13

$ python tools/check_storyboard.py
PASS  shots=13 lines=13 frames_span=0..2290

$ python tools/check_final_assets.py
PASS  html_kb=57.6 html_static_hits=0 mp4_duration=76.333333 mp4_size_mb=17.35 mp4_faststart=True wav_sec=76.3333 wav_format=ch=1 width=2 rate=48000 srt_cues=13 manifest_files=19

$ node tools/asset-live-check.mjs index.html
CLEAN  FRAMES=2290 FPS=30 hasDraw=true layoutBoxesAt0=3 layoutBoxesAt1000=6 cues=12 requests=1 externalRequests=0 pageErrors=0

$ node <skill>/layout-check.mjs index.html --every 0.1
CLEAN: no text collisions in 764 sampled frames (every 0.1s).

$ node <skill>/asset-audit.mjs index.html
0 static hit(s)（live 检查在 Windows file:// 下误报页面自身请求，见 §9）
```

说明：`check_script.py` 的 `estimated_speech_duration=87.30s` 仍是**文字估算**（3.7 字/秒），与 M4 实测 71.73 s 不同；实际时间轴以 `data/timeline.json` 为准。

## 16. 文件 SHA-256

| 文件 | SHA-256 |
|---|---|
| `index.html` | `fc4438368c7d2c2efdcbfff105c4fef1eec21ed1dd5e73e7dd5e1bad5f127662` |
| `dist/vanadium-frontier-animation.mp4` | `6f309aab7ba0e4b3692caddb0b710ef183b0d9cdb767a0e3a643f3d900e89e52` |
| `dist/audio/vanadium_voiceover_48k_mono.wav` | `3f349e73891eef37300e26f3552ad28ed194e0734dcc2ff663131c6bf02392b5` |
| `dist/audio/lines/L01_48k.wav` | `92963053b92e26363b5795accb43dd336d09c5818e00405beb8b463ea5b90a4d` |
| `dist/audio/lines/L02_48k.wav` | `8eaa3b54e952b5c206d7736d3dc7c4346510a2dbc46116faf99326f10042261c` |
| `dist/audio/lines/L03_48k.wav` | `497620fb0071ff3590a2c75e23726882747ffa168fee582c3b9b0a78cf654bb5` |
| `dist/audio/lines/L04_48k.wav` | `f328c5fb95cdf7abe626a98e52e02783fa2072e3a5d27399f6016f991a14b5f3` |
| `dist/audio/lines/L05_48k.wav` | `bac8553afde5983e6dc936e0903ea4b560db2e6466b1b42dca1ef8382759d99d` |
| `dist/audio/lines/L06_48k.wav` | `08a932f5e23b815d50ca5a949549c770cf174037b2071c7bab0733301387b829` |
| `dist/audio/lines/L07_48k.wav` | `7842cbfbe0acb381a7e996595f45a1699efa9fa4835fc0d012377f6376c78a22` |
| `dist/audio/lines/L08_48k.wav` | `a8d895023634f22319378511bf2fd291c2ec4f90d5f73936ae08a73cf6bf5a75` |
| `dist/audio/lines/L09_48k.wav` | `c12e949d8c23b755155e808b4fd9710ff55607f0775c5d0279416d39ce5ecacb` |
| `dist/audio/lines/L10_48k.wav` | `2137ce9feb51f9a66255920f346fb819c2f07e91b41631bf5b2e3f1d13f52f6e` |
| `dist/audio/lines/L11_48k.wav` | `8ca61f6e165033dee62ca8d43da12448a24c10b5b611ba9739fe44522e99aae9` |
| `dist/audio/lines/L12_48k.wav` | `61865ae7b60460b82808d38f3ab9fe688f6f464e0743931f86fd273e90f82083` |
| `dist/audio/lines/L13_48k.wav` | `f9c30982efe1eadeafbdaf06b89d876b4927dacf84fe2fc5c8bea98cfea8eac3` |
| `dist/vanadium-frontier-animation.srt` | `2b0f837ac53a0daf760435463ccc53ee3e7b44f90ab3a553b35fd3043eb24208` |
| `data/timeline.json` | `06b4b97abc2d216df56b152421d9e7400d68b0c230100c3d7195e865e7312fc9` |
| `data/storyboard.json` | `9f4a652334564c2e4667f22f981b284b2cbabd082ad8f426bdfe328dfb64c299` |

同时写入 `dist/SHA256SUMS.txt`（19 个文件）。

## 17. Git 提交 SHA

| 提交 | 说明 |
|---|---|
| `f9d702a` | feat(m2): freeze narration v004 and record delegated decisions |
| `e7c66a8` | feat(m4): generate narration and build verified audio timeline |
| `61d0f74` | feat(m5): complete storyboard and visual direction |
| `c949145` | feat(m6): build standalone canvas animation master |
| `c8a8747` | fix(m5): constrain storyboard cameras to safe margins |
| `64d1dcf` | feat(m7): render and validate classroom animation |
| 本提交 | docs(m8): finalize production QA and delivery manifest |

基线：`fb4d170`（M2.2 完成时）→ `f9d702a`（v004 冻结）。工作区除历史遗留 1 字节未跟踪文件 `PROMPT-for-gpt.txt` 外干净。

## 18. 尚存限制与未解决问题

| 编号 | 问题 | 影响 | 现状 / 建议 |
|---|---|---|---|
| W1 | **旁白语速超目标**：实测逐句 3.62–5.05 字/秒，全片均值 4.50 字/秒；6 句（L08–L13，4.72–5.05）超过 `docs/03` 的硬上限 4.5 字/秒，全部高于 3.3–4.0 目标带 | 课堂后排听感偏快 | 免费层不支持调速（弹窗要求付费，未点）；禁止 `atempo`/拉伸；未改写脚本。可选项：a) 付费调速重生成；b) 接受现状（均值恰在 4.5 上限）；c) 改写脚本删句并重跑 M4 |
| W2 | **术语发音未人工听检**（无音频输入、无 ASR、未装依赖） | 17 个术语仍 `pending_audio_test`，不能声称发音已核验 | 交付前请人工听一遍 13 条（`dist/audio/lines/`），按 `pronunciation.json` 逐词核对；若发现异读，重生成对应句 |
| W3 | 实际总长 76.33 s，短于 D2 的“约 90 秒”目标 | 片长比计划短约 15% | 由 TTS 实际语速决定；未为凑时长拉伸或改速；若必须 90 s 需放慢语速（付费）或增写内容 |
| W4 | TTS 页面「下载」按钮弹推广框且本轮未落盘；改用「生成记录」页下载 | 无内容影响（同一结果） | 已在 `docs/09-m4-audio-log.md` 记录；每句积分、文件名、哈希可追溯，但无 API trace id |
| W5 | 每句只返回 1 条结果（未出现“两段音频”） | 无备选 take | 无法对比择一；已逐条做客观 QC（时长/削波/静音/完整性） |
| W6 | 技能 `asset-audit.mjs` 的 live 检查在 Windows `file://` 下误报页面自身请求 | 仅影响该脚本的 live 输出 | 静态扫描 0 hit；用 `tools/asset-live-check.mjs` 做 live 检查（CLEAN） |
| W7 | 文档中“90 秒/87.30 s 估算”与实际 76.33 s 并存 | 易误读 | 估算仅用于脚本阶段；实际时间轴以 `data/timeline.json` 与 §4 为准 |

**最终状态：COMPLETE WITH WARNINGS**（交付物齐全且自动检查全部通过；W1 语速与 W2 未人工听检需用户知悉/决定）。


---

## 19. M9 状态引用（2026-12-24 追加，不改写本报告历史结论）

本报告是 M4–M8 当时交付的历史记录（片长 76.332 s / 2290 帧、句间停顿 0.25 s、W1 语速警告）。M9 在其基础上只做了**课堂播放优化与交付加固**，未重生成旁白、未改科学内容：

- 新增决策 D8（`docs/09-production-decisions.md`）：句间停顿改为逐句 0.8–1.4 s（`data/pacing.json`，共 13.2 s），片头/片尾仍各 0.8 s；镜像新总长 **86.532 s / 2596 帧 / 86.5333 s**。
- 镜头边界改为“本句语音开始 → 下一句语音开始”（停顿期间保留上一镜头画面、隐藏字幕）；HTML 预览改为播到末帧停住不循环、字幕只在语音区间显示；渲染器加固（preflight 契约检查、pageerror 中止、ffprobe 复检）。
- 术语听检状态拆分：14 个口播术语仍为 `pending_audio_test` / `human_review_required`（**未人工听检**），3 个仅屏幕显示术语标 `not_spoken`；见 `docs/12-audio-listening-guide.md`。
- W1（原始语音 4.50 字/秒、六句超 4.5 上限）**仍然成立**；M9 的 3.80 字/秒是含停顿的整体呈现节奏，不是发音速度。
- 最新状态、全部新读数与哈希以 **`docs/12-m9-release-report.md`** 为准；变量输出、旧 MP4/WAV/SRT/HTML 已备份到 `temp/m9-baseline/`（不进 Git）。
