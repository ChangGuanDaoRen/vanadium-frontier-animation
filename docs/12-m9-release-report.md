# M9 发布与优化报告（2026-12-24）

- 仓库：`ChangGuanDaoRen/vanadium-frontier-animation`（`main`）
- M8 基线：`a9dc6a56b4ddf4add4858cd2cda721f7446a99af`（已备份至 `temp/m9-baseline/`，含 M8 MP4/WAV/SRT/HTML/timeline/storyboard 与 `BASELINE-SHA256SUMS.txt`，不进 Git）
- 脚本 `v004` 未改；科学内容与语音样本资产未改；未调用 Fish Audio、未调速、未用 `atempo`。
- **M9 最终状态：COMPLETE WITH WARNINGS**（交付与检查全部完成；W1 原始语速警告保留、W2 术语未人工听检保留）

## 1. M9 采用的 D8 决策

| 项 | 内容 |
|---|---|
| 决策编号 | D8（课堂旁白节奏优化；`decision_source=user_delegated_recommendation`） |
| 决策记录 | `docs/09-production-decisions.md`（D8 行 + 变更记录）与 `data/pacing.json` |
| 做法 | 不换音色、不重生成、不调速、不用 `atempo`、不拉伸；只调整句间数字静音 |
| 生效日期 | 2026-12-24 |
| 范围 | 仅时间轴/镜头边界/HTML 预览/渲染与验收；不改 13 句科学文本 |

## 2. 原始语音时长

- 13 句语音实测之和：**71.7324 s**（与 M8 完全一致；逐句 `LXX_48k.wav` 字节未变，SHA-256 与 `temp/m9-baseline/audio_lines/` 一致）
- 原始语音平均语速：**4.50 字/秒**（323 汉字 / 71.7324 s）；L08–L13 六句 4.72–5.05 字/秒，仍高于 4.5 字/秒硬上限（该事实未因停顿而改变）

## 3. 新句间停顿配置（`data/pacing.json`，pacing `p1`）

| 位置 | 停顿(s) |
|---|---:|
| L01 后 | 0.8 |
| L02 后 | 0.9 |
| L03 后 | 1.2 |
| L04 后 | 1.1 |
| L05 后 | 1.1 |
| L06 后 | 0.9 |
| L07 后 | 1.3 |
| L08 后 | 1.2 |
| L09 后 | 1.2 |
| L10 后 | 1.0 |
| L11 后 | 1.1 |
| L12 后 | 1.4 |
| 片头 | 0.8 |
| 片尾 | 0.8 |
| **停顿合计** | **13.2** |

## 4. 新总时长

- 片头 0.8 + 语音 71.7324 + 句间停顿 13.2 + 片尾 0.8 = **86.5324 s**
- 视频时长：**86.5333 s**（音频母版补齐到同长度）；MP4 实测 `86.533333 s`

## 5. 新总帧数

- **2596 帧** @ 30 fps（原 2290 帧）；帧规则：`frame = floor(sec * 30 + 0.5), computed from absolute seconds (no per-line accumulation)`
- 与任务书预估 2596 帧一致（`floor(86.5324 × 30 + 0.5) = 2596`）；无需额外差异说明。

## 6. 原始语音语速 vs 整体呈现节奏

| 指标 | 数值 | 含义 |
|---|---:|---|
| 原始语音片段平均语速 | 4.50 字/秒（323 / 71.7324） | 熊大 13 条语音本身的发音速度，未变；六句超 4.5 上限 |
| 含句间停顿的整体呈现节奏 | **3.80 字/秒**（323 / (71.7324 + 13.2)） | 课堂听感节奏，含停顿；**不是**发音速度 |

M9 没有、也不能把增加停顿说成改变了熊大的发音速度；`docs/11-production-qa-report.md` 的 W1 警告继续保留。

## 7. timeline 变化

- `data/timeline.json`：`pacing_version=p1`、`pacing_source=data/pacing.json`、新增 `gaps_total_sec=13.2`；每句新增 `gap_after_sec` 与 `gap_end_frame`；`total_sec 76.3324 → 86.5324`、`total_frames 2290 → 2596`、`video_sec 76.3333 → 86.5333`；顶层旧单值 `gap_sec`（0.25）已移除，改由 pacing 提供。
- `tools/build_audio.py` 不再硬编码 `GAP=0.25`：读取 `data/pacing.json`，只**插入数字静音**重建母版 WAV（默认跳过已存在的 13 条 `LXX_48k.wav`，逐字节保持原样）；`tools/check_timeline.py` 同样读 pacing 校验。

| 句 | 起始(s) | 结束(s) | 时长(s) | gap_after(s) | 起始帧 | 结束帧 | 语速(字/s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| L01 | 0.800 | 4.509 | 3.709 | 0.8 | 24 | 135 | 4.31 |
| L02 | 5.309 | 9.306 | 3.997 | 0.9 | 159 | 279 | 4.25 |
| L03 | 10.206 | 15.222 | 5.016 | 1.2 | 306 | 457 | 3.99 |
| L04 | 16.422 | 22.926 | 6.505 | 1.1 | 493 | 688 | 4.46 |
| L05 | 24.026 | 29.355 | 5.329 | 1.1 | 721 | 881 | 4.50 |
| L06 | 30.455 | 36.254 | 5.799 | 0.9 | 914 | 1088 | 3.62 |
| L07 | 37.154 | 42.771 | 5.616 | 1.3 | 1115 | 1283 | 4.10 |
| L08 | 44.071 | 50.001 | 5.930 | 1.2 | 1322 | 1500 | 4.72 |
| L09 | 51.200 | 57.914 | 6.713 | 1.2 | 1536 | 1737 | 4.77 |
| L10 | 59.114 | 64.260 | 5.146 | 1.0 | 1773 | 1928 | 5.05 |
| L11 | 65.260 | 71.007 | 5.747 | 1.1 | 1958 | 2130 | 4.87 |
| L12 | 72.107 | 79.056 | 6.949 | 1.4 | 2163 | 2372 | 4.89 |
| L13 | 80.456 | 85.732 | 5.277 | 0.0 | 2414 | 2572 | 4.74 |

## 8. storyboard 变化

- 镜头边界改为 **shot i = [第 i 句语音 start_frame, 第 i+1 句语音 start_frame)**（首镜从 0，末镜到 2596）；旧规则是“上一句结束帧 → 本句结束帧”。
- 停顿期间保留上一镜头（相机继续缓动/推近、环境粒子运动持续），下一场景只在下一句语音开始时进入；字幕在停顿/片头/片尾隐藏。
- `data/storyboard.json` 新增 `shot_boundary_rule`、`pause_behavior`、每镜 `speech_start_frame / speech_end_frame / gap_tail_sec`；`tools/check_storyboard.py` 校验上述边界与“语音完整落在本镜内”；`docs/10-storyboard-and-visual-direction.md` 已同步新帧号/时间。

| Shot | 句 | 帧区间 | 时间(s) | 语音帧 | 停顿尾部(s) |
|---|---|---|---|---|---:|
| S01 | L01 | 0–159 | 0.00–5.30 | 24–135 | 0.8 |
| S02 | L02 | 159–306 | 5.30–10.20 | 159–279 | 0.9 |
| S03 | L03 | 306–493 | 10.20–16.43 | 306–457 | 1.2 |
| S04 | L04 | 493–721 | 16.43–24.03 | 493–688 | 1.1 |
| S05 | L05 | 721–914 | 24.03–30.47 | 721–881 | 1.1 |
| S06 | L06 | 914–1115 | 30.47–37.17 | 914–1088 | 0.9 |
| S07 | L07 | 1115–1322 | 37.17–44.07 | 1115–1283 | 1.3 |
| S08 | L08 | 1322–1536 | 44.07–51.20 | 1322–1500 | 1.2 |
| S09 | L09 | 1536–1773 | 51.20–59.10 | 1536–1737 | 1.2 |
| S10 | L10 | 1773–1958 | 59.10–65.27 | 1773–1928 | 1.0 |
| S11 | L11 | 1958–2163 | 65.27–72.10 | 1958–2130 | 1.1 |
| S12 | L12 | 2163–2414 | 72.10–80.47 | 2163–2372 | 1.4 |
| S13 | L13 | 2414–2596 | 80.47–86.53 | 2414–2572 | 0.0 |

## 9. HTML 预览修复

- **播放结束**：不再 `% FRAMES` 循环；到达最后一帧自动暂停并停在末帧，按钮回到“播放”，进度条停在最大；再次播放/空格从第 1 帧重播；单帧步进（←/→）与 Home 正常；`window.draw(frame)` 纯函数不变（同帧两次 `toDataURL` 完全一致，冒烟测试 `det:true`）。
- **字幕时机**：`src/main.js` 改为按 `timeline.lines[].start_frame/end_frame` 判断——只有当前帧位于某句语音区间内才显示该句 `subtitle_text`；片头、句间停顿、片尾全部隐藏（冒烟实测：帧 10 隐藏、帧 80 显示 L01、帧 139 隐藏、帧 159 显示 L02、帧 1289 隐藏、帧 2493 显示 L13、帧 2591 隐藏）。
- 仍为 DOM 叠加层，不进入 `draw()`、不烧录进 MP4；HTML 仍不加载任何音频。

## 10. 渲染器错误处理修复（`tools/render-film.mjs`）

- 渲染前 preflight：页面加载失败 / `pageerror` / 缺 `window.draw` / `FRAMES != data/timeline.json total_frames` / `FPS != 30` / canvas 非 1920×1080 / `CUES` 数量不等于 12 → 立即 `RENDER FAIL` 并以非零退出，不写最终 MP4。
- 渲染中任意 `pageerror` 或抓帧异常 → 中止并删除未完成的临时输出。
- 渲染后 ffprobe 复检：h264 / 1920×1080 / yuv420p / 30 fps / `nb_frames == 2596` / AAC 48 kHz mono / 音频与视频时长 == `video_sec` / `moov` 在 `mdat` 之前（faststart）→ 全部通过才 rename 到 `dist/vanadium-frontier-animation.mp4`。
- 本次实测输出：`preflight ok: FRAMES=2596 FPS=30 canvas=1920x1080 cues=12` → `video encoded: 2596 frames` → `RENDER OK: …/dist/vanadium-frontier-animation.mp4 frames=2596 duration=86.533333s size=18.66MB`（约 6 分 24 秒）。

## 11. 音频客观检查结果

- `python tools/check_audio.py` PASS：13 raw MP3（44.1 kHz mono mp3）+ 13 selected MP3（与 raw 字节一致）+ 13 条 48 kHz mono PCM s16le WAV（时长与 timeline 及音频日志一致）+ 母版 WAV 86.5333 s；13 条 raw SHA-256 全部与 `docs/09-m4-audio-log.md` 一致；pacing 有效（gap 0.8–1.4 s、总 13.2 s、仅 L01–L12）；pronunciation 17 条元数据一致。
- 逐条语音 `LXX_48k.wav` 的 SHA-256 与 `temp/m9-baseline/audio_lines/` 完全相同（未改动语音样本）；峰值 −1.7～−3.4 dB、无削波、无新增静音异常。

## 12. 术语听检结果

- **未进行人工听检，也未运行 ASR**（环境无音频输入、无 ASR，且不安装新依赖）。
- `data/pronunciation.json`：14 个**口播**术语保持 `tts_verification_status=pending_audio_test` / `audio_review_status=human_review_required`（新增 `spoken_in_audio`、`spoken_rendering` 字段）；3 个**仅屏幕显示**术语（`cm²/h`、`CE`、`2.28×10⁻⁷`）改为 `not_spoken` / `not_applicable_display_only`。
- 人工听检清单见 `docs/12-audio-listening-guide.md`（逐句：WAV/MP3 路径、原文、重点检查词、时长与起止时间、勾选栏）。
- `docs/09-m4-audio-log.md` §8 已把“客观文件检查”与“实际发音听检”分开记录。

## 13. contact sheet 与关键帧审查结果

- 新生成：`frames/contact-sheet-2fps.jpg`（173 帧）、`frames/contact-sheet-1fps.jpg`（87 帧）、`frames/keyframes/S01.jpg`–`S13.jpg`（13 张动作拍）、`frames/pauses/{first_frame,gap_after_L01,gap_after_L03,gap_after_L07,gap_after_L12,last_frame}.jpg`、`frames/mp4_frame_47s.png`。
- 逐项目视检查通过：标题/公式无裁切；无文字碰撞（layout-check CLEAN，866 采样帧）；价态颜色语义一致；对数坐标标注与 10⁻⁷…10⁻⁴ 上标正确；转引标注（>8.1 Å / 4.12 Å “（转引）”、“水合离子尺寸为论文转引值”）完整；作者解释虚线框与“作者解释（非直接观测）”存在；单电池条件“单电池 · 200 mA/cm²”保留；停顿窗口帧保持上一镜头（如 L07 停顿帧 1302 仍为“致密结构 + 蛋形大孔”WAXS 画面，相机持续推近），未提前切入下一场景；首帧/末帧正常；MP4 抽帧与 HTML 渲染一致。
- 本轮未发现新的画面缺陷（M8 已修复的 12 项保持修复）；`frames/` 整体被 `.gitignore` 忽略。

## 14. MP4 FFprobe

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
            "bit_rate": "1640807",
            "nb_frames": "2596"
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
            "bit_rate": "158768",
            "nb_frames": "4058"
        }
    ],
    "format": {
        "duration": "86.533333",
        "size": "19562047",
        "bit_rate": "1808509"
    }
}
```

（`moov` 位于 `mdat` 之前；已确认 faststart。）

## 15. HTML 离线性检查

- `node tools/asset-live-check.mjs index.html`：`FRAMES=2596 FPS=30 hasDraw=true layoutBoxesAt0=3 layoutBoxesAt1000=9 cues=12 requests=1 externalRequests=0 pageErrors=0` → **CLEAN**。
- 技能 `asset-audit.mjs` 静态扫描：**0 static hit(s)**（无 `<img>/<audio>/<video>`、外链 CSS/JS、data: URI、url()、@import、@font-face、fetch/XHR、new Image/Audio、动态 import、带扩展名文件引用、长 base64；其 Windows `file://` live 检查仍会把页面自身请求误报，故以 `asset-live-check.mjs` 为 live 依据）。
- 技能 `layout-check.mjs --every 0.1`：`CLEAN: no text collisions in 866 sampled frames`。

## 16. SRT 检查

- `dist/vanadium-frontier-animation.srt`：13 条；时间码与 `data/timeline.json` 每句语音起止一致（旧版 0.25 s 停顿时间轴已作废）；每条不跨越句间停顿；文本等于 `subtitle_text`；每行 ≤28 汉字、单行；最短 3.709 s；无重叠/负时间；`check_timeline.py` PASS。

## 17. ZIP 发布包路径

- `C:\Users\ChangGuanDaoRen\Desktop\vanadium-frontier-animation\dist\release\vanadium-frontier-animation-v1.0.0.zip`
- 大小 27,890,612 字节（26.60 MB）；6 个条目：`README.txt`、`index.html`、`vanadium-frontier-animation.mp4`、`vanadium-frontier-animation.srt`、`audio/vanadium_voiceover_48k_mono.wav`、`SHA256SUMS.txt`（均位于 `vanadium-frontier-animation-v1.0.0/` 下）。
- 不含原始 MP3、源码、临时 PNG 帧、本地缓存；未上传 GitHub Release。

## 18. ZIP 完整性

- `python tools/package_release.py` PASS：`zipfile.testzip()` 无坏文件；解压到 `temp/m9-zip-check/` 后逐文件 SHA-256 与源文件一致；包内 `SHA256SUMS.txt` 与解压结果一致。
- ZIP SHA-256：`03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b`

## 19. 全部 SHA-256

| 文件 | SHA-256 |
|---|---|
| `index.html` | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` |
| `dist/vanadium-frontier-animation.mp4` | `8fe58f1a270896e803fa35d3b162fee1c560345535bc8df65fbfcb6426f6c63a` |
| `dist/audio/vanadium_voiceover_48k_mono.wav` | `57b3c352389ddbcd55f2494f95c5ba61aef2304bc71e8bc12f6e82d73605799a` |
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
| `dist/vanadium-frontier-animation.srt` | `0421228b4eddc8e706819d598e4310a79b20ca80e82217d7de76cb9b892d1d91` |
| `data/timeline.json` | `43f49f14205d0b77a02f7089a26fabc793818aaf6299ccec94da984e44ad3d0c` |
| `data/storyboard.json` | `6008c7a3b9fdedcfd9d5de76479f0264ed047622f8bf7d4857e494345ca5d425` |
| `data/pacing.json` | `5e8ccc70dde97279faea2fb3de9bc62685aa1c4669f205156409f086d40c199e` |
| `dist/release/vanadium-frontier-animation-v1.0.0.zip` | `03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b` |

M8 基线备份（`temp/m9-baseline/BASELINE-SHA256SUMS.txt`）保留原值用于对比；`dist/SHA256SUMS.txt` 由 `tools/check_final_assets.py` 生成（含 ZIP 自身）。

## 20. Git 提交

| 提交 | 说明 |
|---|---|
| `a9dc6a5` | （基线）docs(m8): finalize production QA and delivery manifest |
| `db17d49` | `fix(m9): improve classroom pacing and preview timing` |
| `9ff3823` | `test(m9): strengthen media and render validation` |
| `（本提交）` | `docs(m9): finalize classroom delivery and release package` |

未提交 MP4 / WAV / MP3 / ZIP / PNG 帧；历史遗留 1 字节未跟踪文件 `PROMPT-for-gpt.txt` 保持原样。

## 21. 仍然存在的警告

| 编号 | 警告 | 状态 |
|---|---|---|
| W1 | 原始语音语速偏快：平均 4.50 字/秒，L08–L13 六句 4.72–5.05 字/秒 > 4.5 硬上限 | **仍然存在**（M9 只改善含停顿呈现节奏至 ≈3.80 字/秒，未改发音速度；免费层调速需付费、后期变速被禁止） |
| W2 | 14 个口播术语未经人工听检（无音频感知/ASR；未装依赖） | **仍然存在**（保持 `pending_audio_test` / `human_review_required`，见 `docs/12-audio-listening-guide.md`） |
| W3 | 免费额度/计费无 API trace id，追溯依赖积分变化+文件名+SHA-256 | 记录在案（未变） |
| W4 | 技能 `asset-audit.mjs` 的 Windows `file://` live 检查误报页面自身请求 | 以 `tools/asset-live-check.mjs` 替代；静态扫描 0 hit（未变） |
| W5 | 每句仅 1 条 TTS take（无备选） | 记录在案（未变） |

**最终状态：COMPLETE WITH WARNINGS**（全部交付物生成并通过自动检查；W1、W2 需用户知悉/人工补完）。

## 22. 统一验证输出（`python tools/validate_all.py`，2026-12-24 实际运行）

```text
check                                                           exit  status   detail
------------------------------------------------------------------------------------------------------------------------
python tools/check_evidence.py                                     0  PASS     PASS
python tools/check_script.py                                       0  PASS     PASS
python tools/check_audio.py                                        0  PASS     PASS
python tools/check_timeline.py                                     0  PASS     PASS
python tools/check_storyboard.py                                   0  PASS     PASS
python tools/check_final_assets.py                                 0  PASS     PASS
node tools/asset-live-check.mjs index.html                         0  PASS     CLEAN
node <skill>/layout-check.mjs index.html --every 0.1               0  PASS     CLEAN: no text collisions in 866 sampled frames (every 0.1s)
node <skill>/asset-audit.mjs index.html (static)                   0  WARNING  0 static hits; live check on Windows file:// mis-flags the page's own request

TOTAL checks=9 fail=0 warning=1
WARNING: node <skill>/asset-audit.mjs index.html (static) -> 0 static hits; live check on Windows file:// mis-flags the page's own request (see docs/11 §9)
VALIDATION: PASS
```

`python tools/check_final_assets.py` 明细（exit 0）：`html_kb=58.2 html_static_hits=0 mp4_duration=86.533333 mp4_size_mb=18.66 mp4_faststart=True wav_sec=86.5333 wav_format=ch=1 width=2 rate=48000 srt_cues=13 zip_present=True zip_size_mb=26.6 zip_entries=6 manifest_files=21`。
