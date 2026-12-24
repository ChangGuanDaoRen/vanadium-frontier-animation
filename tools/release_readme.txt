钒前沿动画 · 全钒液流电池的膜（Vanadium Frontier Animation v1.0.0）
================================================================

本压缩包是课堂投影用动画的正式发布包（2026-12-24）。

【包里有什么】
  vanadium-frontier-animation.mp4    正式成片：1920×1080 / 30 fps / H.264 (yuv420p) / AAC 48 kHz 单声道
                                     片长 86.533 s（2596 帧），含熊大音色完整旁白（无背景音乐、不烧录字幕）
                                     —— 课堂正式播放请用这个文件
  vanadium-frontier-animation.srt    独立中文字幕（13 条），默认不烧录；需要时在播放器里手动加载
  audio/vanadium_voiceover_48k_mono.wav  独立旁白母版：48 kHz / 单声道 / PCM 16-bit，可用于重剪或再混音
  index.html                         单文件 Canvas 2D 动画母版（离线、无外部资源、不含音频）
                                     —— 用于画面预览、单帧查看，不是带声音的播放源
  SHA256SUMS.txt                     包内文件（不含本清单自身）的 SHA-256 校验值
  README.txt                         本说明

【怎么播放】
  1. 把整个包解压到本地文件夹。
  2. 用常见播放器（PotPlayer / VLC / Windows 媒体播放器）打开 vanadium-frontier-animation.mp4，
     分辨率 1920×1080、16:9、全屏、原速播放。
  3. 如需字幕：在播放器里加载同名 .srt（默认不烧录进画面）。
  4. 如需单独使用旁白：使用 audio/vanadium_voiceover_48k_mono.wav（48 kHz 单声道 PCM）。
  5. 查看画面母版：双击 index.html，用 Chrome/Edge 打开（空格播放/暂停，←/→ 单帧，Home 回开头，
     可开关“字幕预览”）；页面不加载也不播放音频。

【课堂现场提示】
  - 提前 10 分钟检查：投影 16:9、全屏、音量、系统通知静音。
  - 视频是 30 fps 录好的成片，不要用浏览器全屏网页代替正式播放。
  - 旁白平均发音语速约 4.50 字/秒（偏快，见下“已知限制”）；句间停顿已加到 0.8–1.4 s，
    含停顿的整体呈现节奏约 3.80 字/秒，片长 86.5 s。

【校验】
  Windows PowerShell（在解压目录运行）：
    Get-FileHash .\vanadium-frontier-animation.mp4 -Algorithm SHA256
    Get-FileHash .\audio\vanadium_voiceover_48k_mono.wav -Algorithm SHA256
    Get-FileHash .\index.html -Algorithm SHA256
  结果应与 SHA256SUMS.txt 中的值一致。

【已知限制（请知悉）】
  - 旁白由 Fish Audio 网页版（熊大音色 + S3 Pro 模型，免费额度）逐句生成；原始语音未变速/未拉伸。
    实测有 6 句原始语速超过 4.5 字/秒的课堂硬上限（M9 已用句间停顿改善整体节奏，但不改变发音速度本身）。
  - 专业术语的实际发音尚未经人工听辨（项目作者环境无音频感知能力）；发布前建议按项目内
    docs/12-audio-listening-guide.md 的清单人工听一遍 13 句。
  - 文献与证据出处、科学口径说明见项目仓库（docs/ 与 data/evidence.json）；本包不含源码与文献 PDF。

【许可与来源】
  本片为课堂科普用途自制动画；科学数据来自公开论文（2025 年 NPBI 多孔膜研究及 2 篇综述），
  图中结构均为示意图（非严格比例），不复制原论文图片。
