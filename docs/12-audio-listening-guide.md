# 旁白人工听检指南（M9）

- 日期：2026-12-24
- 适用文件：`dist/audio/lines/L01_48k.wav` … `L13_48k.wav`（48 kHz 单声道 PCM），对应原始 MP3：`temp/m4/raw/L01_a.mp3` … `L13_a.mp3`（等价副本 `temp/m4/selected/L01.mp3` … `L13.mp3`）
- 为什么需要人工听检：M9 环境没有音频感知能力（无音频输入、无 ASR，且本轮不安装新依赖）。已完成的检查只是**客观文件检查**（格式、时长、削波、静音、哈希）；**没有**任何一句被人工或机器听辨过，因此 `data/pronunciation.json` 中 14 个口播术语全部保持 `pending_audio_test` / `human_review_required`。

## 1. 两种 QC 的边界

| 检查项 | 状态 |
|---|---|
| 文件可读性（13 条 MP3 / 13 条 WAV / 母版 WAV） | 已完成（`tools/check_audio.py` PASS） |
| 格式与采样率（44.1 kHz MP3 / 48 kHz mono PCM WAV） | 已完成 |
| 文件完整性（时长与 WAV 帧数一致、SHA-256 与日志一致） | 已完成 |
| 音量与削波（峰值 −1.7～−3.4 dB，无 0 dB 削波） | 已完成 |
| 时长（逐句 3.709–6.949 s，语音合计 71.732 s） | 已完成 |
| 实际词语发音 | **未完成**（需要人耳） |
| 专业术语是否读错 | **未完成**（需要人耳） |

## 2. 怎么听（约 10 分钟）

1. 逐条播放 `dist/audio/lines/LXX_48k.wav`（或对应的 `temp/m4/raw/LXX_a.mp3`），可对照 `data/timeline.json` 的起止时间播放母版 `dist/audio/vanadium_voiceover_48k_mono.wav`。
2. 对照下面每句的 `tts_text` 与“重点检查”，确认：无漏字、无多字、无截断、无异常停顿、无爆音、术语读法正确。
3. 若某句不合格：在 `data/pronunciation.json` 对应术语的 `notes` 记下问题，并在 `docs/09-m4-audio-log.md` 记录句号；需要重生成时回到 Fish Audio 网页版（熊大 `2640063170` + S3 Pro，免费额度）单句重做，保留旧文件。
4. 只有**真正听过并且确认正确**的术语，才能把 `tts_verification_status` 改为 `verified_in_audio`、`audio_review_status` 改为 `human_reviewed_pass`，并在 `docs/09-m4-audio-log.md` 记录听检人 / 日期 / 文件哈希。

## 3. 听检清单（按句）

| 句 | 时间（s） | 时长（s） | 旁白原文（tts_text） | 重点检查 | 文件 | 结果 |
|---|---:|---:|---|---|---|---|
| L01 | 0.800–4.509 | 3.709 | 全钒液流电池，能量储存在钒电解液里。 | 全钒液流电池；电解液 | `dist/audio/lines/L01_48k.wav` · `temp/m4/raw/L01_a.mp3` | ☐ 通过 ☐ 需重做 |
| L02 | 5.309–9.306 | 3.997 | 同一种钒，靠氧化态变化储存和释放电能。 | 氧化态变化；储存和释放电能 | `dist/audio/lines/L02_48k.wav` · `temp/m4/raw/L02_a.mp3` | ☐ 通过 ☐ 需重做 |
| L03 | 10.206–15.222 | 5.016 | 正极液是五价和四价钒，负极液是三价和二价钒。 | 五价；四价；三价；二价（价序是否清楚、不跳字） | `dist/audio/lines/L03_48k.wav` · `temp/m4/raw/L03_a.mp3` | ☐ 通过 ☐ 需重做 |
| L04 | 16.422–22.926 | 6.505 | 正负极液隔着膜：既要抑制钒离子交叉，又要让质子通过，维持电荷平衡。 | 抑制钒离子交叉；质子通过；维持电荷平衡 | `dist/audio/lines/L04_48k.wav` · `temp/m4/raw/L04_a.mp3` | ☐ 通过 ☐ 需重做 |
| L05 | 24.026–29.355 | 5.329 | 但膜要抑制钒离子交叉，又要保持质子传导，往往难以兼得。 | 抑制钒离子交叉；保持质子传导；往往难以兼得 | `dist/audio/lines/L05_48k.wav` · `temp/m4/raw/L05_a.mp3` | ☐ 通过 ☐ 需重做 |
| L06 | 30.455–36.254 | 5.799 | 2025 年，研究者用刚性含萘聚苯并咪唑，做出超薄多孔膜。 | 2025 年（读“二零二五年”）；刚性含萘聚苯并咪唑（全称逐字）；超薄多孔膜 | `dist/audio/lines/L06_48k.wav` · `temp/m4/raw/L06_a.mp3` | ☐ 通过 ☐ 需重做 |
| L07 | 37.154–42.771 | 5.616 | 大孔间是致密结构，宽角 X 射线散射估算孔径约三点六埃。 | 致密结构；宽角 X 射线散射（不读字母 W-A-X-S）；三点六埃（不读字母 Å） | `dist/audio/lines/L07_48k.wav` · `temp/m4/raw/L07_a.mp3` | ☐ 通过 ☐ 需重做 |
| L08 | 44.071–50.001 | 5.930 | 转引的水合离子尺寸，都大于三点六埃的致密孔；膜厚仅一点四微米。 | 转引的；水合离子；三点六埃；一点四微米（不读“mu m”） | `dist/audio/lines/L08_48k.wav` · `temp/m4/raw/L08_a.mp3` | ☐ 通过 ☐ 需重做 |
| L09 | 51.200–57.914 | 6.713 | 作者认为，超薄膜厚度和较高亲水性，有助于减轻小孔对质子传输的不利影响。 | 作者认为；超薄膜厚度；较高亲水性 | `dist/audio/lines/L09_48k.wav` · `temp/m4/raw/L09_a.mp3` | ☐ 通过 ☐ 需重做 |
| L10 | 59.114–64.260 | 5.146 | 四价钒酰离子渗透率，约为纳菲昂二一二的二百六十四分之一。 | 四价钒酰离子（“酰”读 xiān，不读 xī）；纳菲昂二一二（不是“二百一十二”）；二百六十四分之一 | `dist/audio/lines/L10_48k.wav` · `temp/m4/raw/L10_a.mp3` | ☐ 通过 ☐ 需重做 |
| L11 | 65.260–71.007 | 5.747 | 面积电阻零点零一五欧姆平方厘米，约为纳菲昂二一二的五分之一。 | 面积电阻；零点零一五欧姆平方厘米（不读 Ω / cm²）；纳菲昂二一二；五分之一 | `dist/audio/lines/L11_48k.wav` · `temp/m4/raw/L11_a.mp3` | ☐ 通过 ☐ 需重做 |
| L12 | 72.107–79.056 | 6.949 | 单电池在二百毫安每平方厘米下，能量效率百分之八十一点七二，稳定循环五百圈。 | 单电池；二百毫安每平方厘米；能量效率；百分之八十一点七二；五百圈 | `dist/audio/lines/L12_48k.wav` · `temp/m4/raw/L12_a.mp3` | ☐ 通过 ☐ 需重做 |
| L13 | 80.456–85.732 | 5.277 | 这只是单电池结果；作者解释待验证，电堆和长期运行待检验。 | 作者解释；待验证；电堆；长期运行待检验 | `dist/audio/lines/L13_48k.wav` · `temp/m4/raw/L13_a.mp3` | ☐ 通过 ☐ 需重做 |

## 4. 听检术语表（14 个口播术语）

| 术语 ID | 显示形式 | 口播读法 / 出现位置 | 状态 |
|---|---|---|---|
| T-001 | VO₂⁺ | 五价（L03 口播“正极液是五价和四价钒”，公式 VO₂⁺ 本身不朗读） | `pending_audio_test` / `human_review_required` |
| T-002 | VO²⁺ | 四价钒酰离子（L10 口播“四价钒酰离子渗透率”；L03 口播“四价”） | `pending_audio_test` / `human_review_required` |
| T-003 | V³⁺ | 三价（L03 口播“负极液是三价和二价钒”） | `pending_audio_test` / `human_review_required` |
| T-004 | V²⁺ | 二价（L03 口播“三价和二价钒”） | `pending_audio_test` / `human_review_required` |
| T-005 | NPBI | 刚性含萘聚苯并咪唑（L06 全称口播） | `pending_audio_test` / `human_review_required` |
| T-006 | Nafion 212 | 纳菲昂二一二（L10、L11 口播） | `pending_audio_test` / `human_review_required` |
| T-007 | Å | 埃（L07“三点六埃”、L08“三点六埃”） | `pending_audio_test` / `human_review_required` |
| T-008 | µm | 微米（L08“膜厚仅一点四微米”） | `pending_audio_test` / `human_review_required` |
| T-009 | WAXS | 宽角 X 射线散射（L07 全称口播） | `pending_audio_test` / `human_review_required` |
| T-010 | Ω·cm² | 欧姆平方厘米（L11“零点零一五欧姆平方厘米”） | `pending_audio_test` / `human_review_required` |
| T-011 | mA/cm² | 毫安每平方厘米（L12“二百毫安每平方厘米”） | `pending_audio_test` / `human_review_required` |
| T-014 | EE | 能量效率（L12“能量效率百分之八十一点七二”） | `pending_audio_test` / `human_review_required` |
| T-016 | 1/264 | 二百六十四分之一（L10 口播） | `pending_audio_test` / `human_review_required` |
| T-017 | 1/5 | 五分之一（L11 口播） | `pending_audio_test` / `human_review_required` |

## 5. 不口播、无需听检的术语（仅屏幕显示）

| 术语 ID | 显示形式 | 说明 | 状态 |
|---|---|---|---|
| T-012 | cm²/h | 不读“cm2 per h”。 | `not_spoken` / `not_applicable_display_only` |
| T-013 | CE | 当前 L12 旁白只读能量效率；若后续加入 CE，使用本读法。 | `not_spoken` / `not_applicable_display_only` |
| T-015 | 2.28×10⁻⁷ | 画面保留精确值；当前旁白只说相对倍数“二百六十四分之一”。 | `not_spoken` / `not_applicable_display_only` |

## 6. 另一种节奏指标（避免混淆）

- **原始语音片段语速**：13 条语音未变速、未拉伸，平均 4.50 字/秒（L08–L13 六句 4.72–5.05 字/秒，超过 4.5 字/秒硬上限）。这是 TTS 的发音速度，M9 没有也不能（免费层/禁止变速）改变它。
- **含句间停顿的课堂呈现节奏**：D8 把句间停顿由 0.25 s×12 改为 0.8–1.4 s（共 13.2 s），全片 323 汉字 /（71.732 + 13.2）s ≈ **3.80 字/秒**，总长 86.53 s。这只表示课堂呈现节奏，**不是**发音速度。
- 增加停顿不能消除原始语音的超速事实；`docs/11-production-qa-report.md` 的 W1 警告仍保留。


---

## M11：分批听检与完整提交（更新后的准确流程）

1. **启动本地工作台**（只绑定 127.0.0.1，默认端口 8765）：
   ```bash
   python tools/audio_review_server.py
   ```
   用 Chrome/Edge 打开 `http://127.0.0.1:8765/`（只能用这个地址；服务器校验 Host / Origin / CSRF token / Content-Type）。
2. **分批听检**：每句听完（`played_to_end` 由浏览器 `ended` 事件记录）→ 勾选“我已实际听过本句”→ 给出本句音频质量判定（pass / issue / uncertain / pending）→ 对涉及的口播术语位置逐条判定 → 点 **“保存当前进度”**。
   - 部分进度可以随时保存（`confirmed_human_listened=false`），关闭页面后重新打开会从服务器结果恢复；
   - 已给出判定（非 pending）的句子必须已勾选“我已实际听过本句”且播放到结束；“保存当前进度”不要求全局确认。
3. **全部听完后提交完整听检**：13 句与 17 个口播术语位置全部判定、13 句全部确认、勾选全局确认框 → 点 **“确认全部 13 句并完成听检”**。
   - 完整提交（`confirmed_human_listened=true`）要求 13 句与 17 个位置全部非 pending、每句 `human_confirmed=true`、`played_to_end=true`、时间戳含时区；页面与服务器都会校验，缺一项会被拒绝。
   - 完整提交只表示“全部已被人工判定”，不等于“全部通过”；若有 issue，状态为 `REVIEW_REQUIRED`。
4. **看状态再应用**：
   ```bash
   python tools/apply_audio_review.py            # 默认 dry-run，只打印计划（不写文件）
   python tools/apply_audio_review.py --apply    # 只有完整有效结果才写入 data/pronunciation.json（先备份到 temp/m11-backups/）
   ```
   - 只有术语的**全部**实际口播位置均为 `pass` 才写 `verified_in_audio` / `human_reviewed_pass`；
   - 任一位置 `issue` → `failed_audio_review` / `human_reviewed_issue`（并输出 `REVIEW REQUIRED`）；
   - `uncertain` 或未完成 → 保持 `pending_audio_test` / `human_review_required`。
5. **同步发布状态并复验**：
   ```bash
   python tools/update_release_status.py --apply
   python tools/check_audio.py
   python tools/check_release_state.py
   python tools/validate_all.py
   ```
6. **隐私**：`reports/audio-review-results.json` 已在 `.gitignore` 中，**不会进 Git**；不要在听检人栏或备注里写不希望公开的信息。工作台不自动填写听检人姓名。
7. **如果发现真实读音错误**：按具体句号记录（哪句、哪个术语位置、听到什么），不要默认整段重做，也不要自动重生成全部 13 句；保持 `issue` 记录，需要重生成时再按原平台/原音色/原模型 + 现有免费额度单独处理并重跑时间轴/合成。

说明：`played_to_end` 只是浏览器检测到音频播放到达结束，`human_confirmed` 是使用者本人确认实际听辨；自动化工具不会替代人耳判断。
