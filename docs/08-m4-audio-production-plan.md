# M4 正式配音执行方案（尚未执行）

- 日期：2026-12-23
- 状态：**计划稿**。v003 仍为 `pending_user_approval`，本阶段（M2.2）**未调用 Fish Audio、未生成任何正式音频**。
- 前置条件：用户批准 v003 旁白（D4）并同意进入 M4。
- 相关文件：`docs/05-narration-script.md`、`docs/07-m3-tts-test.md`、`data/script.json`、`data/pronunciation.json`

## 1. 固定配音参数（用户 2026-12-23 已决定，不再重新比较）

| 参数 | 值 |
|---|---|
| 平台 | Fish Audio 网页版（`https://fish.audio/zh-CN/app/text-to-speech/`） |
| 音色 | 熊大 |
| Voice ID | `2640063170` |
| 模型 | Fish Audio S3 Pro |
| 计费 | 现有免费额度（M3 结束时余额 7,925 积分，免费计划 8,000/8,000，重置 2027-01-23） |
| API Key | 不使用 |
| 充值 | 不允许 |
| 其他音色 | 不比较、不试听、不更换 |

## 2. 正式配音流程（待 v003 批准后执行）

1. **按 L01–L13 逐句生成**：每句单独输入 `tts_text`（纯口语中文，不含化学式/单位符号），单独点击「生成语音」，不合并多句。
2. **固定音色与模型**：每句开始前在页面核对音色为「熊大」、模型为「Fish Audio S3 Pro」，并记录页面显示的剩余积分。
3. **单句独立生成**：便于后续时间轴逐句控制；不使用「全部自动加标签」以外的额外音效或标签。
4. **一次生成可能产生两段结果**：页面提示「本次为您生成两段音频，不会额外收费」。必须逐段试听，选择与 `tts_text` 完整对应、无明显截断/重复/异读的一段；不得未经检查就把两段都拼接进去。
5. **下载后立即检查**：每次下载后立刻复制到 `temp/m4/raw/`（`temp/` 已被 `.gitignore` 忽略），命名 `L01.mp3` … `L13.mp3`（含两段时 `L01_a.mp3`、`L01_b.mp3`），并计算 SHA-256。
6. **逐句记录**：写入 `docs/09-m4-audio-log.md`（执行时创建），字段如下：

| 字段 | 说明 |
|---|---|
| line_id | L01–L13 |
| tts_text | 实际输入文本（与 `data/script.json` 逐字一致） |
| file_name | 下载文件名与本地副本名 |
| sha256 | 原始 MP3 哈希 |
| ffprobe | codec / sample_rate / channels / bit_rate / duration |
| credits_before / after | 生成前后页面显示的剩余积分 |
| take_selected | 两段时选了哪一段及理由（听检简述） |
| qc_result | pass / retry / fail 与原因 |

7. **不假定估算等于实际**：单句文字估算时长（3.7 字/秒）只作预算参考；时间轴必须使用 `ffprobe` 实测时长。
8. **异常处理**：某句出现漏字、多字、截断、明显异读（如“钒酰”读错、“二一二”读成“二百一十二”）、时长异常（偏离估算 >30%）时，重生成该句并保留旧文件与记录（不覆盖、不删除），最多重试 2 次；仍不合格则停止并报告，不自行改稿。

## 3. 音频格式处理

M3 实测样本格式：MP3 / 44.1 kHz / 单声道 / 128 kbps（`docs/07-m3-tts-test.md`）。

执行时：

1. **保留原始 MP3**：`temp/m4/raw/` 原样保留，不改码率、不重编码。
2. **ffprobe 检查**：每条都跑 `ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_name,sample_rate,channels,channel_layout,bit_rate -of json`。
3. **解码并重采样至 48 kHz**：用 ffmpeg 解码为 PCM，`-ar 48000`；不得通过修改 WAV 文件头冒充 48 kHz，必须由 ffmpeg 真实重采样并用 `ffprobe` 复核输出确为 48000 Hz。
4. **不得未经听检直接合并**：逐句听检通过后才进入拼接。
5. **不得为统一时长改变语速**：禁止 `atempo`、变速、拉伸或裁剪语句来“凑时长”；超速或超预算时报告并改稿（回 M2 流程升版）。
6. **最终时间轴基于真实音频时长**：生成 `data/timeline.json`，逐句记录真实时长（含小数秒）、起止时间、帧边界（30 fps 取整规则在 M5 定义），不使用 3.7 字/秒的估算值。
7. **声道/格式**：保持单声道旁白；母版 48 kHz PCM；MP4 编码阶段再按 M8 方案处理。

## 4. 术语听辨（质检清单）

以 `data/pronunciation.json` 为清单，逐句听检以下术语的实际发音，**听完再更新** `tts_verification_status`（不得因为文件生成成功就批量标记通过）：

- 化学式与价态：VO₂⁺（五价）、VO²⁺（四价钒酰）、V³⁺（三价）、V²⁺（二价）
- 名称：NPBI → “刚性含萘聚苯并咪唑”；Nafion 212 → “纳菲昂二一二”
- 方法与单位：WAXS → “宽角 X 射线散射”；Å → “埃”；µm → “微米”；Ω·cm² → “欧姆平方厘米”；mA/cm² → “毫安每平方厘米”；cm²/h → “平方厘米每小时”
- 关键词：钒酰（fán xiān）、刚性含萘聚苯并咪唑、二百六十四分之一、五分之一
- 指标：CE → “库仑效率”；EE → “能量效率”

听检结论写入 `data/pronunciation.json` 的 `tts_verification_status` 与 `notes`（例如 `verified_in_audio` / `needs_rewrite`），并附对应 `line_id` 与文件名。

## 5. 免费额度保护

- 只使用网页版现有免费额度；不充值、不调用 API、不购买积分、不切换付费方案。
- 每句生成前记录剩余积分，生成后复核扣减，写入日志。
- 计费规则尚未证实（M3 单样本：75 字符扣 75 积分），不得据此断言“1 字符 = 1 积分”。
- 若剩余积分不足以覆盖剩余句子（按已观测最大单句扣减估算并留余量），立即停止并报告，不自行补充。
- 若页面出现付费/升级提示，不点击、不支付，记录并报告。

## 6. 产出与边界

- 本阶段（M2.2）只写本方案，**不执行**任何生成。
- M4 执行时产出：`docs/09-m4-audio-log.md`（逐句记录）、`data/timeline.json`（真实时长）、`data/pronunciation.json`（听检后状态）、48 kHz 旁白母版（位置待 D6 决定：仓库或 Release 附件）。
- 不生成 SRT、分镜、HTML、Canvas、MP4（属 M5–M8）。
