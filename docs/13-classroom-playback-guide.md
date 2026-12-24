# 课堂播放指南（M9 交付版）

- 日期：2026-12-24
- 适用：大学化学课堂投影（1920×1080，16:9）
- 成片：`dist/vanadium-frontier-animation.mp4`，片长 86.533 s，2596 帧 @ 30 fps，含熊大音色完整旁白（无背景音乐、不烧录字幕）
- 当前发布版本：**v1.0.2**（`data/release.json`）；发布包 `dist/release/vanadium-frontier-animation-v1.0.2.zip` 额外包含 `REFERENCES.txt`、`CLASSROOM-HANDOUT.pdf`、`QUALITY-NOTES.txt`（v1.0.2 相对 v1.0.1 仅补全 MP4 的 BT.709 色彩标签，未重新编码，画面与声音不变）。现场逐项核对请用 `docs/16-classroom-rehearsal-checklist.md`；课前可先跑 `python tools/classroom_preflight.py` 做电脑端自动预检（不等于真实教室试播通过）。

## 1. 正式播放方式（课堂请用 MP4）

- **用 `vanadium-frontier-animation.mp4` 播放**，不要把 HTML 当作带声音的播放源。
- HTML 是动画母版/预览（不含任何音频，见 §4）；正式课堂的声音来自 MP4 内的 AAC 48 kHz 单声道旁白。
- 如需字幕，在播放器里加载同名 `.srt`（见 §5）；默认不烧录。

## 2. 播放环境

| 项 | 要求 |
|---|---|
| 比例 / 分辨率 | 16:9，1920×1080，全屏 |
| 帧率 | 30 fps（原速播放，不要变速） |
| 音频 | 单声道 48 kHz AAC；使用现场音响或教室扩音，提前试音 |
| 系统设置 | 提前关闭通知/屏保/自动更新弹窗，插电并关闭睡眠 |
| 提前 10 分钟 | 打开文件确认能播、音量合适、投影对焦；确认播放器没有自动叠加字幕或拉伸画面 |

播放器建议：PotPlayer / VLC / Windows 媒体播放器（系统自带即可）。任何播放器都不要开“倍速”。

## 3. 片长与节奏（讲解时可直接用）

| 项 | 数值 |
|---|---:|
| 片头静音 | 0.8 s |
| 旁白语音合计（13 句，未变速） | 71.732 s |
| 句间停顿（D8：0.8–1.4 s 逐句） | 13.2 s |
| 片尾静音 | 0.8 s |
| 成片总长 | 86.533 s（2596 帧） |
| 原始语音平均语速 | 4.50 字/秒（偏快；6 句超过 4.5 上限） |
| 含句间停顿的整体呈现节奏 | ≈3.80 字/秒 |

- 句间停顿时画面保留上一镜头并缓慢推近/保持环境运动，**字幕在停顿期间隐藏**，下一场景只在下一句语音开始时进入。
- 停顿加长不是放慢熊大的发音：原始 13 条语音逐字节未改动（M9 只改变插入的静音长度）。

## 4. HTML 母版（预览用，不含音频）

- 文件：`index.html`（单文件、离线、零外部资源、无内嵌音频；Canvas 2D 逐帧计算）。
- 用途：检查画面、单帧查看、投影前的视觉确认；**不播放声音**。
- 操作：双击用 Chrome/Edge 打开；`空格` 播放/暂停；`←`/`→` 单帧步进；`Home` 回第一帧；进度条拖动；`全屏` 按钮；`字幕预览` 复选框（DOM 叠加，仅预览，不进入 MP4）。
- 播放到最后一帧会自动停住（不循环）；再次按空格从第一帧重播。
- 字幕预览只在句子真正的语音区间显示，停顿、片头、片尾不显示字幕。

## 5. 独立 SRT 字幕

- 文件：`vanadium-frontier-animation.srt`，13 条，每条对应一句旁白的真实起止时间（与 `data/timeline.json` 一致），句间停顿无字幕。
- 加载方式：PotPlayer（右键 → 字幕 → 载入字幕）、VLC（字幕 → 添加字幕文件）、Windows 媒体播放器（播放时选择字幕文件）。
- 每条 ≤28 个汉字、单行；最短显示 3.709 s。
- 不要同时开“字幕预览”画面与播放器字幕（HTML 只是预览，不用于正式播放）。

## 6. 独立旁白母版 WAV

- 文件：`audio/vanadium_voiceover_48k_mono.wav`（发布包内）或 `dist/audio/vanadium_voiceover_48k_mono.wav`（仓库本机）。
- 规格：48 000 Hz、单声道、PCM 16-bit（s16le）、86.5333 s。
- 用途：后续重剪、换画面、或原片音响出问题时作为备用音源；逐句 WAV 在 `dist/audio/lines/L01_48k.wav` … `L13_48k.wav`（仓库本机）。

## 7. 文件完整性校验

发布包内 `SHA256SUMS.txt` 列出每个文件的 SHA-256（相对包根目录）。PowerShell 示例：

```powershell
Get-FileHash .\vanadium-frontier-animation.mp4 -Algorithm SHA256
Get-FileHash .\vanadium-frontier-animation.srt -Algorithm SHA256
Get-FileHash .\audio\vanadium_voiceover_48k_mono.wav -Algorithm SHA256
Get-FileHash .\index.html -Algorithm SHA256
```

把输出的 Hash 列与 `SHA256SUMS.txt` 对应行比对即可。Git Bash 里可用：

```bash
sha256sum vanadium-frontier-animation.mp4
```

## 8. 现场排障

| 现象 | 处理 |
|---|---|
| 没声音 | 检查播放器音量、系统输出设备、投影/音响接线；MP4 含完整旁白（AAC 48 kHz 单声道），可先用 WAV 试音 |
| 有画面没声音但 WAV 正常 | 换播放器（VLC/PotPlayer）；确认未静音 |
| 字幕不同步 | 确认加载的是同名 `.srt`（不要用旧版 M8 的 SRT，M9 时间轴已变更） |
| 画面被拉伸/黑边 | 播放器设为 16:9 / 原始比例，全屏 |
| 需要单独画面 | 打开 `index.html`（无声），可单帧步进 |
