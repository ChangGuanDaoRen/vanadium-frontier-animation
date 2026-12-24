钒前沿动画 · 全钒液流电池的膜（Vanadium Frontier Animation v1.0.2）
==================================================================

本压缩包是课堂投影用动画的正式发布包（v1.0.2，2026-12-24）。
v1.0.2 在 v1.0.1（新增科学引用 REFERENCES.txt、一页式课堂讲义 CLASSROOM-HANDOUT.pdf、
质量说明 QUALITY-NOTES.txt）基础上，只做了一处容器级元数据修订：主视频 MP4 用
stream copy 重封装补全 BT.709 色彩标签（color_primaries / color_transfer = bt709）。
H.264 视频包与 AAC 音频包逐包哈希与 v1.0.1 完全一致——画面与声音没有重新编码；
旁白 WAV、字幕、HTML、讲义、引用文件均未改动。

【包里有什么】
  vanadium-frontier-animation.mp4      正式成片：1920×1080 / 30 fps / H.264 (yuv420p) / AAC 48 kHz 单声道
                                       片长 86.533 s（2596 帧），熊大音色完整旁白（无背景音乐、不烧录字幕）
                                       —— 课堂正式播放请用这个文件
  vanadium-frontier-animation.srt      独立中文字幕（13 条），默认不烧录；需要时在播放器里手动加载
  audio/vanadium_voiceover_48k_mono.wav  独立旁白母版：48 kHz / 单声道 / PCM 16-bit，可用于重剪或再混音
  index.html                           单文件 Canvas 2D 动画母版（离线、无外部资源、不含音频）
                                       —— 用于画面预览、单帧查看，不是带声音的播放源
  REFERENCES.txt                       科学引用与证据来源：3 篇已核验文献（含 DOI）、逐句出处、派生值与科学边界
  CLASSROOM-HANDOUT.pdf                一页式课堂讲义（A4，可直接打印发给学生；数字与动画一致）
  QUALITY-NOTES.txt                    本片的质量说明：语速事实、停顿配置、人工听检状态、已知限制
  SHA256SUMS.txt                       包内文件（不含本清单自身）的 SHA-256 校验值
  README.txt                           本说明

【怎么播放】
  1. 把整个包解压到本地文件夹。
  2. 用常见播放器（PotPlayer / VLC / Windows 媒体播放器）打开 vanadium-frontier-animation.mp4，
     分辨率 1920×1080、16:9、全屏、原速播放（不要开倍速）。
  3. 如需字幕：在播放器里加载同名 .srt（默认不烧录进画面）。
  4. 如需单独使用旁白：使用 audio/vanadium_voiceover_48k_mono.wav（48 kHz 单声道 PCM）。
  5. 查看画面母版：双击 index.html，用 Chrome/Edge 打开（空格播放/暂停，←/→ 单帧，Home 回开头，
     可开关“字幕预览”）；页面不加载也不播放音频；播放到末帧会自动停住，不循环。
  6. 讲义：打印 CLASSROOM-HANDOUT.pdf（A4 单页）；引用格式见 REFERENCES.txt。

【课堂现场提示】
  - 提前 10 分钟检查：投影 16:9、全屏、音量、系统通知静音；详见项目 docs/13-classroom-playback-guide.md。
  - 视频是 30 fps 录好的成片，不要用浏览器全屏网页代替正式播放。
  - 旁白原始发音语速平均 4.50 字/秒（偏快，6 句超过 4.5 字/秒）；M9 已把句间停顿加到 0.8–1.4 s
    （共 13.2 s），含停顿的整体呈现节奏约 3.80 字/秒，片长 86.5 s。停顿不改变发音速度本身。

【校验】
  Windows PowerShell（在解压目录运行）：
    Get-FileHash .\vanadium-frontier-animation.mp4 -Algorithm SHA256
    Get-FileHash .\audio\vanadium_voiceover_48k_mono.wav -Algorithm SHA256
    Get-FileHash .\index.html -Algorithm SHA256
  结果应与 SHA256SUMS.txt 中的值一致。

【已知限制（请知悉）】
  - 旁白由 Fish Audio 网页版（熊大音色 2640063170 + S3 Pro 模型，免费额度）逐句生成；原始语音未变速/未拉伸。
    实测 L08–L13 六句原始语速 4.72–5.05 字/秒，超过 4.5 字/秒课堂硬上限；M9 仅用句间停顿改善整体节奏。
  - 专业术语的实际发音尚未经人工听辨（生成环境无音频感知能力）；14 个口播术语在项目内仍为待听检状态。
    建议按项目 docs/12-audio-listening-guide.md 人工听一遍 13 句（项目内提供本地听检工作台 tools/audio-review.html）。
  - 文献与证据出处、科学口径边界见 REFERENCES.txt 与项目 docs/14-reference-and-evidence-sheet.md；
    本包不含源码、文献 PDF 与原始 MP3。

【许可与来源】
  本片为课堂科普用途自制动画；科学数据来自公开论文（2025 年 NPBI 多孔膜研究及 2 篇综述，DOI 见 REFERENCES.txt），
  图中结构均为示意图（非严格比例），不复制原论文图片。
