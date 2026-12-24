# Vanadium Frontier Animation — 全钒液流电池的膜（课堂投影动画）

大学化学课堂 d 区元素科普短片：以 2025 年 **NPBI@HEP 超薄多孔膜** 为锚点，讲清全钒液流电池隔膜“抑制钒离子交叉 vs 保持质子传导”的权衡。1920×1080 / 30 fps，片长 86.533 s（2596 帧），单人旁白（Fish Audio 网页版 · 熊大音色 · S3 Pro 模型），无背景音乐，画面全部由 Canvas 2D 代码逐帧生成。

- 当前版本：脚本 `v004` · 节奏配置 `pacing p1`（决策 D8）· 发布包 `v1.0.0`
- 最终状态：**COMPLETE WITH WARNINGS**（见 `docs/12-m9-release-report.md` 末尾与 `docs/11-production-qa-report.md`）

## 交付物

| 交付物 | 位置 | 说明 |
|---|---|---|
| 正式成片 MP4 | `dist/vanadium-frontier-animation.mp4` | 1920×1080 / 30 fps / H.264 yuv420p (tv, bt709) / AAC 48 kHz mono / `+faststart`；含完整旁白 |
| 发布 ZIP | `dist/release/vanadium-frontier-animation-v1.0.0.zip` | 课堂携带用：MP4 + SRT + WAV + index.html + README.txt + SHA256SUMS.txt |
| 旁白母版 WAV | `dist/audio/vanadium_voiceover_48k_mono.wav` | 48 kHz / 单声道 / PCM s16le / 86.5333 s |
| 逐句 WAV | `dist/audio/lines/L01_48k.wav` … `L13_48k.wav` | 13 条 48 kHz 单声道（TTS 原始 MP3 在 `temp/m4/raw/`） |
| 独立字幕 SRT | `dist/vanadium-frontier-animation.srt` | 13 条，对应每句旁白真实起止时间（不烧录） |
| 动画母版 HTML | `index.html` | 单文件、离线、Canvas 2D、零外部资源、**不含音频** |
| 时间轴 / 分镜 / 节奏 | `data/timeline.json`、`data/storyboard.json`、`data/pacing.json` | 实际音频时长 + D8 句间停顿 + 镜头边界 |
| 课堂播放指南 | `docs/13-classroom-playback-guide.md` | 正式播放方式、环境、排障 |
| 听检指南 | `docs/12-audio-listening-guide.md` | 14 个口播术语逐句人工听检清单 |
| 发布报告 | `docs/12-m9-release-report.md` | M9 全部读数、哈希、检查输出 |
| M8 QA 报告（历史） | `docs/11-production-qa-report.md` | M4–M8 的完整记录 |

> 大文件（MP4 / WAV / MP3 / ZIP / PNG 帧）不进 Git：`dist/`、`temp/`、`frames/` 均在 `.gitignore` 中。HTML、源码、JSON、文档、脚本进 Git。

## 怎么播放

- **课堂正式播放**：用 `dist/vanadium-frontier-animation.mp4`（或发布包里的同名文件），全屏、原速、16:9；需要字幕时手动加载同名 `.srt`。详见 `docs/13-classroom-playback-guide.md`。
- **预览画面（无声音）**：浏览器打开 `index.html`。`空格` 播放/暂停，`←`/`→` 单帧，`Home` 回开头，进度条、全屏、字幕预览开关（DOM 叠加，不会烧录进视频）。HTML 不加载也不播放音频。
- **独立音频**：`dist/audio/vanadium_voiceover_48k_mono.wav`（备用旁白母版）。

## 如何重新构建 / 渲染 / 验证（无需安装新依赖）

环境：Node 26、Python 3.13、ffmpeg/ffprobe 9.1、Chrome、`playwright-core`（已在 `node_modules/`）。

```bash
# 1) 重建单文件 HTML 母版（读取 src/ + data/timeline.json + data/storyboard.json + data/script.json）
node tools/build-html.mjs

# 2) 重新生成完整 WAV / timeline.json / SRT（读取 data/pacing.json 与 13 条逐句 WAV；不动语音样本）
python tools/build_audio.py

# 3) 重新渲染 MP4（preflight 契约检查 → PNG 逐帧 → libx264 yuv420p → AAC 48 kHz mono → faststart → ffprobe 复检）
node tools/render-film.mjs

# 4) 打发布 ZIP（含解压与 CRC/哈希复验）
python tools/package_release.py

# 5) 全量验证（6 个 Python 检查器 + 零资源 live 检查 + 全片布局碰撞检查 + 静态资源审计）
python tools/validate_all.py
```

单独运行：

```bash
python tools/check_evidence.py      # 证据台账与 content brief 一致性
python tools/check_script.py        # 旁白脚本 v004 与术语/朗读元数据
python tools/check_audio.py         # 音频资产、pacing、听检状态
python tools/check_timeline.py      # timeline 与 WAV/SRT/帧边界
python tools/check_storyboard.py    # 分镜覆盖、边界规则、科学画面限制
python tools/check_final_assets.py  # HTML/MP4/WAV/SRT/ZIP + SHA-256 清单
node tools/asset-live-check.mjs index.html
```

## 证据与研究来源

- 证据台账：`data/evidence.json`（13 条：12 verified + 1 rejected 推断）、`data/sources.json`（4 篇文献，3 篇全文核验）
- 内容基线：`docs/01-content-brief.md`；证据台账说明：`docs/02-evidence-ledger.md`；研究审阅：`docs/00-research-review.md`、`reports/20261223-钒前沿动画-研究结论与执行方案.md`
- 旁白终稿：`docs/05-narration-script.md`、`data/script.json`（v004）；审阅记录：`docs/06-m2-review.md`
- 课堂标准：`docs/03-classroom-standards.md`；决策记录：`docs/09-production-decisions.md`
- 配音：`docs/07-m3-tts-test.md`、`docs/08-m4-audio-production-plan.md`、`docs/09-m4-audio-log.md`
- 分镜/视觉：`docs/10-storyboard-and-visual-direction.md`；M8 QA：`docs/11-production-qa-report.md`

## 已知限制（请知悉）

1. 原始旁白语速偏快：13 条语音平均 4.50 字/秒，L08–L13 六句 4.72–5.05 字/秒，超过 4.5 字/秒课堂硬上限；M9 只通过加长句间停顿（0.8–1.4 s，共 13.2 s）把含停顿的整体呈现节奏调到 ≈3.80 字/秒，未改变发音速度。
2. 14 个口播术语的发音**尚未人工听检**（生成环境无音频感知能力、未装 ASR），`data/pronunciation.json` 中仍为 `pending_audio_test` / `human_review_required`；请按 `docs/12-audio-listening-guide.md` 人工听一遍。
3. 3 个仅屏幕显示的术语（`cm²/h`、`CE`、`2.28×10⁻⁷`）不口播，已标 `not_spoken`。

## 许可与用途

课堂科普自制动画；科学数据来自公开发表的 NPBI 多孔膜论文与综述（见 `data/sources.json`），所有结构图为示意图（非严格比例），不复制原论文图片。
