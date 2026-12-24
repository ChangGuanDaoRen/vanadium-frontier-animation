# M11 最终验收加固与人工听检闭环报告（2026-12-24）

- 仓库：`ChangGuanDaoRen/vanadium-frontier-animation`，分支 `main`
- M11 执行基线 HEAD：`2619a2e31794931fcd166657e3460b7e3619adec`（M10 最终提交）
- 基线备份：`temp/m11-baseline/`（v1.0.0/v1.0.1 ZIP、M10 原始 MP4/WAV/SRT/HTML、13 条逐句 WAV、timeline/storyboard/pacing/pronunciation/release JSON、handout HTML/PDF，附 `SHA256SUMS.txt`，不进 Git）
- **M11 最终状态：COMPLETE WITH WARNINGS — AUDIO HUMAN REVIEW PENDING / CLASSROOM HARDWARE TEST PENDING**
  （全部可由程序完成的加固与验收已完成；W1 原始语速、W2 人工听检、W7 真实教室测试仍如实保留）

## 1. 执行基线与 Git 状态

- HEAD `2619a2e`，`main` 与 `origin/main` 同步；工作区仅历史遗留 1 字节未跟踪文件 `PROMPT-for-gpt.txt`（未改未删）；未执行 reset/clean/强制回退。
- M9、M10 全部资产保留：`temp/m9-baseline/`、原始 MP3/WAV、v1.0.0 ZIP、v1.0.1 ZIP、历史报告（docs/11、docs/12-m9、docs/17 原表）均未删改。

## 2. M10 工作流审计结论

- 发现 1（阻断部分保存）：`audio_review_lib.validate_results()` 无条件要求 `confirmed_human_listened=true`，而该字段语义是“全部 13 句已人工确认”，导致只听完部分句子时无法在服务器保存进度（只能靠浏览器 localStorage）。→ §3 修复。
- 发现 2（状态机漏洞）：整句音频质量（`verdict`）与术语发音（`term_checks`）未完全分离；results 里已有 issue 但未 apply 时，整体状态可能仍显示 PENDING。→ §5 修复。
- 发现 3（服务器）：POST 无 Origin/Host/CSRF/Content-Type 校验，无写锁与唯一临时文件，哈希冲突未区分状态码。→ §4 修复。
- 发现 4（隐私）：`reports/audio-review-results.json` 未在 `.gitignore`。→ §11 修复。
- 发现 5（科学校验）：`build_handout.py` 仅对整份 evidence.json 做字符串查找（含无关的 13.62），`build_references.py` 硬编码文献信息。→ §12 修复。
- 发现 6（报告）：docs/17 §13 把与 M9 逐字节相同的文件误标为“变化/新增”（比较基准错用了 M8 清单）。→ §14 勘误。
- 发现 7（媒体）：M10 报告保留 MP4 `color_primaries/color_transfer=unknown`（W6）。→ §15 无损修复并发布 v1.0.2。

## 3. 部分听检保存问题及修复

- `tools/audio_review_lib.py` 重写校验语义：`confirmed_human_listened=false` 的**部分进度**允许保存；但任何非 pending 的句子/术语位置仍必须 `human_confirmed=true` + `played_to_end=true` + 带时区的 ISO-8601 `checked_at`；`confirmed_human_listened=true` 仅当 13 句与 17 个位置全部非 pending（即“全部已听检”，不代表全部通过）。
- 时间戳必须带时区（`Z` 或 `±hh:mm`），拒绝本地无时区时间；重复/缺失/越界 occurrence 一律拒绝；`terms[]` 必须与 `lines[].term_checks` 完全一致；pending 项不得带 `checked_at`。
- `tools/audio-review.html` 改为两个按钮：**“保存当前进度”**（部分、`confirmed=false`，允许随时保存）与 **“确认全部 13 句并完成听检”**（客户端先校验 13 句+17 位置全部判定、人工确认、播放完成、全局确认勾选，不满足则不发送）。
- 状态面板实时显示：已听检确认 n/13、句判定 pass/issue/uncertain/pending、发音位置已判断 n/17、已判定/全局确认、当前状态（DRAFT / READY_TO_APPLY / ALL_PASS / REVIEW_REQUIRED / STALE_AUDIO）；刷新后从服务器结果恢复（`GET /api/state`），localStorage 仅作额外草稿。

## 4. 本地服务器安全与并发加固（`tools/audio_review_server.py`）

| 防护 | 实现 | 测试结果 |
|---|---|---|
| 监听 | 仅 `127.0.0.1`（默认 8765） | — |
| Host 校验 | 必须等于 `127.0.0.1:<port>`，否则 403 | 通过（恶意 Host 403） |
| Origin 校验 | 必须等于 `http://127.0.0.1:<port>`；缺失/null/外部 → 403 | 通过 |
| CSRF token | 每进程 `secrets.token_hex(24)`，注入页面 `<meta name=csrf-token>`，POST 需 `X-CSRF-Token` | 通过（缺失/错误 403；页面 GET / 不含占位符） |
| Content-Type | 仅 `application/json`，否则 415 | 通过 |
| 请求体上限 | 4 MB，超限 413；空体/坏 JSON 400 | 通过 |
| 写入路径 | 仅服务器固定路径（CLI --results），客户端无法指定 | 通过 |
| 访问白名单 | `/`、`/api/state`、`/audio/L01..L13_48k.wav`（支持 Range）；无目录列表、无任意文件 | 通过（未知 WAV 404、`../` 404、`/data/script.json` 404） |
| CORS/OPTIONS | 无 CORS 头；OPTIONS → 405 | 通过 |
| 哈希冲突 | results 中音频 sha256 与当前 WAV 不符 → 409 `stale_audio` | 通过 |
| 并发写入 | `threading.Lock` + 唯一临时文件（pid+uuid）+ fsync + `os.replace` | 通过（8 并发 POST 后文件仍为完整 JSON，无残留 tmp） |

## 5. review JSON 状态逻辑修复（两维度分离）

- `tools/check_audio.py` 分别输出 `LINE_AUDIO_REVIEW`（13 句整句音频质量）、`TERM_PRONUNCIATION_REVIEW`（14 术语/17 位置）、`OVERALL_AUDIO_REVIEW`（ALL_PASS / PENDING / REVIEW_REQUIRED）。
- 任一整句 verdict=issue 或任一术语位置 issue → `OVERALL_AUDIO_REVIEW=REVIEW_REQUIRED`（即使 14 个术语全部 pass，只要某句整句 issue 也不能 ALL PASS）。
- 结果里已有 issue 但尚未 apply 时，立即报 `REVIEW_REQUIRED` 并附 `Human issue exists in review results; apply_audio_review.py has not yet synchronized pronunciation metadata.`，不会因未 apply 被隐藏成 PENDING。
- 任何音频哈希不符（manifest 过期或 results 针对旧音频）→ `STALE_AUDIO`/`REVIEW_REQUIRED`；`verified_in_audio` / `failed_audio_review` 均要求完整有效的 results + `audio_review` 证据块（逐位置 line_id、phrase、当前 sha256、verdict 与 results 一致、带时区的 reviewed_at）。
- `summary` 明确区分 `all_reviewed` / `all_pass` / `has_issue` / `has_uncertain` / `pending`；`overall_state()`：REVIEW_REQUIRED >（all_reviewed → ALL_PASS 或 READY_TO_APPLY）> PENDING。

## 6. failed_audio_review 证据严格校验

- failed 术语必须来自完整有效 results（`confirmed_human_listened=true` + 全部 13 句/17 位置非 pending + 时区时间戳），且：`audio_review.result == "issue"`；证据覆盖该术语在 manifest 的全部 occurrence；每条 `(line_id, phrase)` 唯一；`sha256` 等于当前 WAV 哈希；`verdict` 与 results 一致；`reviewed_at` 合法。任一缺失 → FAIL（不会放过“只写 result=issue”的空证据）。

## 7. `.gitignore` 隐私修复

- 新增：`reports/audio-review-results.json`、`.json.tmp`、`.json.*.tmp`、`.json.bak`、`.json.*.bak`。`git check-ignore -v reports/audio-review-results.json` 命中规则（第 13 行）。未忽略整个 `reports/`（研究报告仍入库）。
- 本轮所有浏览器/服务器/单元测试均使用临时 results 文件；**正式 `reports/audio-review-results.json` 不存在**，未产生/未提交任何私人听检记录；测试后临时文件已清理。

## 8. 科学证据结构化校验（`tools/build_handout.py`）

- 去掉整份 JSON 字符串查找（含无关的 `13.62`），改为 `validate_evidence()` 对指定 evidence ID 做结构断言：
  - E-008：S-001、3.6 Å、claim/conditions 含 WAXS 与致密；E-008a=direct_measurement；E-008b=cited_literature_value（转引）。
  - E-009：S-001、2.28e-7、cm²/h、claim 含 6.01 与 VO²⁺ 与 Nafion 212（非“纳菲昂”口播词）、conditions 含 渗透池/1.4/VO²⁺/Nafion 212。
  - E-010：S-001、4.12 Å 转引；E-010a=cited_literature_value；E-010b/E-010c=author_interpretation；conditions 含“作者解释”。
  - E-011：S-001、0.015 Ω·cm²、claim 含 面积电阻/0.08/Nafion 212；不得出现“电导率”。
  - E-012：S-001、98.57 / 81.72 / 500、conditions 含“单电池”与 200 mA/cm²。
  - 派生值：L10 `6.01e-5 / 2.28e-7`（≈263.6，rounded 含 264，tts 含“二百六十四分之一”，来源 E-009）；L11 `0.08 / 0.015`（≈5.33，rounded/tts 含 1/5 或 五分之一，来源 E-011）。
  - L08 口播含“转引”；L09 含“作者认为”“亲水性”；L12 含 单电池/二百毫安每平方厘米/八十一/七二/五百；L13 含“电堆”。
- 输出 MD/HTML 后再做必需/禁用词检查（必需 2.28×10⁻⁷、6.01×10⁻⁵、0.015、0.08、3.6 Å、1.4 µm、>8.1 Å、4.12 Å、98.57、81.72、500、200 mA/cm²、1/264、1/5、转引、作者解释、面积电阻、不是质子电导率、单电池、WAXS；禁用“0.015 是质子电导率”“已实现商业化”等）。

## 9. handout 与 references 生成器修复

- `tools/build_handout.py`：结构化校验 + 生成 `docs/15-…md` 与 A4 单页 `dist/handout/classroom-handout.html`（`node tools/print_handout.mjs` → PDF，1 页）。PDF 209,040 字节（未变，讲义内容未变）。
- `tools/build_references.py`：文献引用（作者缩写、标题、期刊、年份、DOI）改为从 `data/sources.json` 动态生成；页码/图表/分量来自 `data/evidence.json`；派生值公式取自 `data/script.json`；只列 S-001/S-002/S-003（`full_text_verified=true`）；S-004 永不进入正式列表与发布包 REFERENCES.txt（仅 docs/14 内部说明 S-004 缺口）。
- L13 性质拆分：E-012 → “单电池实验范围（该句‘这只是单电池结果’限定 E-012 的单电池条件，不是新的测量）”；E-010 → “作者解释部分（‘作者解释待验证’指 E-010b/c）”；并加注：“电堆和长期运行也待检验”是基于论文实验范围作出的**边界判断**，既非电堆实测也非长期商业运行验证。

## 10. 自动测试结果

- `python -m unittest discover -s tests -v`：**Ran 62 tests — OK**
  - `tests/test_audio_review.py`（24）：部分进度可保存不可 apply、非 pending 需确认/播放完成/时区时间戳、complete 语义、多句重复术语、整句 issue vs 术语 pass 分离、术语 issue/uncertain、未 apply 的 issue 立即 REVIEW_REQUIRED、failed 证据严格性、sha 冲突、显示类术语、缺确认、非法状态对、坏 JSON、重复/缺失 occurrence、terms 与 lines 冲突、pending 行上的 occurrence 判定、manifest 过期、临时目录往返。
  - `tests/test_audio_review_server.py`（14）：CSRF 注入、/api/state、WAV 白名单与路径穿越、OPTIONS 405、有效部分保存、坏 Origin/缺 Origin/null、坏 Host、缺/错 CSRF、text/plain 415、坏 JSON 400、超限 413、stale sha 409、非法 payload 400、8 并发保存后 JSON 完整无残留 tmp。
  - `tests/test_handout_evidence.py`（15）：真实数据通过；E-009 值/单位/缺失/来源错误、E-010a/E-008b 转引被改直接测量、E-011 写成电导率、E-012 去单电池条件、派生分子/结果篡改、L08 去转引 → 均 FAIL；引用由 sources.json 动态生成；S-004 强制未核验；release REFERENCES 含各 DOI、无 S-004；L13 拆分记录存在。
  - `tests/test_quality_metrics.py`（3）：真实指标（323 字、71.7324 s、13.2 s、4.50、3.80、L08–L13 超限、最快 L10 5.05、最慢 L06 3.62、2596 帧、14 口播/3 仅显示）与“指标来自输入而非硬编码”。
  - `tests/test_release_assets.py`（6）：release.json v1.0.2 字段与版本一致、旧 ZIP 哈希未变、v1.0.2 条目/内部 SHA256SUMS/QUALITY-NOTES 数值、MP4 bt709 四标签、release_state 与声明一致。
- 浏览器端到端（真实 Chrome + 本地服务器，临时 results/pron，不写正式数据）：13 句卡/13 audio/14 术语卡/3 仅显示；L01 播到 ended 记 played_to_end、playbackRate=1；**部分保存成功**（`confirmed=false`，仅 L01 非 pending，状态 PASS/PENDING）；刷新后从服务器恢复（已确认 1/13）；未完成时点“确认全部 13 句并完成听检”被客户端拦下；13 句播到结束并全部判定 pass + 全局确认后完整提交成功（`confirmed=true`，13 行/14 术语，状态 ALL_PASS）；`apply_audio_review.py` dry-run 对临时副本显示 `terms: pass=14 …`。

## 11. `validate_all.py` 完整输出

```text
check                                                                   exit  status          detail
--------------------------------------------------------------------------------------------------------------------------------------------
python tools/check_evidence.py                                             0  PASS            PASS
python tools/check_script.py                                               0  PASS            PASS
python tools/check_audio.py                                                0  WARNING         PASS; AUDIO HUMAN REVIEW PENDING (spoken terms not yet human-reviewed)
python tools/check_timeline.py                                             0  PASS            PASS
python tools/check_storyboard.py                                           0  PASS            PASS
python tools/check_final_assets.py                                         0  PASS            PASS
python tools/check_release_state.py                                        0  PASS            PASS
python -m unittest discover -s tests                                       0  PASS            OK
node tools/asset-live-check.mjs index.html                                 0  PASS            CLEAN
node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts/layout-check.mjs index.html --every 0.1     0  PASS            CLEAN: no text collisions in 866 sampled frames (every 0.1s).
node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts\asset-audit.mjs (static scan)     0  WARNING         0 static hits; live check mis-flags the page's own request on Windows

TOTAL checks=11 fail=0 skip=0 warning=2
WARNING: python tools/check_audio.py -> PASS; AUDIO HUMAN REVIEW PENDING (spoken terms not yet human-reviewed)
WARNING: node C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts\asset-audit.mjs (static scan) -> 0 static hits; live check mis-flags the page's own request on Windows file://
VALIDATION: PASS (with warnings)
```

## 12. M10 报告 hash 勘误

- 已在 `docs/17-m10-release-and-acceptance-report.md` 末尾追加“M11 审核勘误”：原 §13 中 index.html、MP4、母版 WAV、SRT、timeline、storyboard、pacing、v1.0.0 ZIP 被误标为“变化/新增”，实际与 M9 正式哈希（docs/12 §19）**逐字节一致**；原因是比较基准确误用了 `temp/m9-baseline/SHA256SUMS.txt`（M9 开始前的 M8 清单）。表内 hash 本身正确，仅“与 M9 基线”列错误；历史表格保留不改写。

## 13. FFmpeg remux 色彩元数据尝试结果

| 项 | remux 前（v1.0.1 正式 MP4） | remux 后（v1.0.2 正式 MP4） |
|---|---|---|
| 文件字节 / SHA-256 | 19,562,047 / `8fe58f1a270896e803fa35d3b162fee1c560345535bc8df65fbfcb6426f6c63a` | 19,562,066 / `ab407f554292e0f047142a2637a9377af1ee4ae8e46a02b9086e1aee4250195d` |
| color_range / color_space | tv / bt709 | tv / bt709 |
| color_primaries / color_transfer | unknown / unknown | **bt709 / bt709** |
| 视频包（pts,dts,dur,size,datahash） | 2596 包，CSV SHA-256 `01ada028f2a770cabf76b268613ea57c33b41ff89d32e01b208cd944bfea24fa` | 完全相同（同哈希） |
| 音频包 | 4058 包，CSV SHA-256 `2825c0b46584434910155222e95ca7ae60fd7ffc0cd0ba50a02665557b53f14b` | 完全相同（同哈希） |
| 解码帧 framemd5 | 视频 2596 帧 / 音频 4057 块 | 逐行 diff = 0（完全一致） |
| 时长 / 帧数 / 编码 | 86.533333 s / 2596 / H.264 High@4.0 yuv420p + AAC 48 kHz mono | 相同 |
| faststart | moov<mdat | moov=36 < mdat=95899，仍为 faststart |

- 命令：`ffmpeg -y -i <v1.0.1.mp4> -map 0 -c copy -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart <v1.0.2.mp4>`（**未使用任何编码器**）。
- 结论：**仅容器级元数据变化**（+19 字节 colr 原子）；H.264/AAC 编码包逐包哈希一致，画面与声音未重新编码。原始 v1.0.1 MP4 保留在 `temp/m11-baseline/vanadium-frontier-animation-v1.0.1.mp4`。
- 源码修复：`tools/render-film.mjs` 在最终音视频合并步骤同样加上 `-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709`；用已有 `temp/m7/video_only.mp4` + 母版 WAV 单独验证该合并命令：输出四标签全 bt709，视频包 CSV 哈希与原始一致（`01ada028…`）。未来新渲染自动带全标签。

## 14. 是否生成 v1.0.2 / 版本状态

- **已生成 v1.0.2**：`dist/release/vanadium-frontier-animation-v1.0.2.zip`，28,107,525 字节（26.81 MB），9 个条目，SHA-256 `d8a001d8b788350ed511fb46d3150cea9c39bca069197e1e3417a2f60766b541`。
- 保留：v1.0.0 ZIP（`03f004e4…`，27,890,612 B）、v1.0.1 ZIP（`7fdf6089…`，28,106,924 B）均未覆盖未删除；`data/release.json` 的 `previous_releases` 记录二者哈希并在 check_release_state 中校验未变。
- `media_container_metadata_changed=true`、`encoded_streams_changed=false`、`visual_content_changed=false`、`audio_content_changed=false`、`media_content_changed=false`；其余媒体（WAV/SRT/HTML/逐句 WAV/timeline/storyboard/pacing）哈希与 M9/M10 完全一致。

## 15. v1.0.0 / v1.0.1 / v1.0.2 保留状态

| 版本 | ZIP | 大小 | SHA-256 | 状态 |
|---|---|---:|---|---|
| v1.0.0（M9） | `dist/release/vanadium-frontier-animation-v1.0.0.zip` | 27,890,612 | `03f004e4bfc30cf52f67698a0a2deda9140152330f6108d57f32c5def64ad99b` | 保留（历史） |
| v1.0.1（M10） | `dist/release/vanadium-frontier-animation-v1.0.1.zip` | 28,106,924 | `7fdf6089de40abfa3e746bf558b1547b75ff12e9c09a3bd5f1238719c7d94e9f` | 保留（历史；MP4 色彩标签不全） |
| v1.0.2（M11，当前） | `dist/release/vanadium-frontier-animation-v1.0.2.zip` | 28,107,525 | `d8a001d8b788350ed511fb46d3150cea9c39bca069197e1e3417a2f60766b541` | **当前正式发布** |

## 16. 共享质量指标与发布状态同步

- 新增 `tools/quality_metrics.py`：从 script/timeline/pacing/pronunciation（及可选 results）动态计算：汉字总数 323、语音 71.7324 s、停顿 13.2 s、原始平均 4.50 字/秒、含停顿呈现节奏 3.80 字/秒、超 4.5 上限句 L08–L13（4.72–5.05）、最快 L10 5.05、最慢 L06 3.62、14 口播/3 仅显示术语等。`package_release.py` 的 QUALITY-NOTES.txt 全部由该模块生成（不再硬编码数字）。
- 新增 `tools/release_state.py` + `tools/update_release_status.py` + `tools/check_release_state.py`：从真实数据推导 `release_status` / `audio_review_status` / warnings（W1 语速、W2 人工听检 pending、W6 色彩标签、W7 真实教室测试 pending），可 dry-run 或 `--apply` 写入 release.json，并由 check_release_state 阻断过期状态。当前派生：`release_status=COMPLETE_WITH_WARNINGS`、`audio_review_status=PENDING`、`OVERALL_AUDIO_REVIEW=PENDING`。
- 新增 `tools/classroom_preflight.py`：电脑端预检（文件/哈希/MP4 规格含 bt709/WAV/SRT 13/HTML 静态 0 hit/PDF 1 页/REFERENCES/ZIP CRC+解压/发布状态），实测 `AUTOMATED PREFLIGHT: PASS`，并明确输出 `CLASSROOM HARDWARE TEST: PENDING`（自动预检通过 ≠ 真实教室试播通过）。

## 17. 最终资产 SHA-256（M11 结束）

| 文件 | SHA-256 |
|---|---|
| `index.html` | `7f2dce4005171a5b7e16692adc5b68ed0669284eb50084c7c0e6a15ce3c2a827` |
| `dist/vanadium-frontier-animation.mp4` | `ab407f554292e0f047142a2637a9377af1ee4ae8e46a02b9086e1aee4250195d` |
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
| `data/release.json` | `8d67b300a31e06a4e4bb86b05b1f543ee825762ad1cfb67848f3f58107dacce1` |
| `data/audio-review-manifest.json` | `97b6e9e08ef060aa9ddbd59ab508463fa838768016b18bbfdd135fb1c3baaef5` |
| `dist/handout/classroom-handout.html` | `18d32e4e63a64b127462a4fb6ad5a2e6e1d7718995e5583e2330626ae42d317b` |
| `dist/handout/classroom-handout.pdf` | `69bdfb6a54edf8a62d06a893680a4c44db8847bed88c121fb08a8436ea7ee14d` |
| `docs/14-reference-and-evidence-sheet.md` | `70c4e03b811ed902b192109606fb5c32a1b8c72a477af93e507e7528ed7a81cc` |
| `docs/15-classroom-one-page-handout.md` | `6cb17eb5898681a98f52ee2e85d7423d7d1be58127060e17f463534cfe71d69b` |
| `tools/release_REFERENCES.txt` | `d6d3356874634f73d297f54f1daf892f1eeadc9271429c2a36960375f297884b` |
| `dist/release/vanadium-frontier-animation-v1.0.2.zip` | `d8a001d8b788350ed511fb46d3150cea9c39bca069197e1e3417a2f60766b541` |

## 18. M11 Git 提交

| 提交 | 说明 |
|---|---|
| `2865d46` | fix(m11): support partial audio review and draft persistence |
| `e376080` | security(m11): protect local audio review endpoint |
| `2252c90` | fix(m11): separate line audio review from term pronunciation state |
| `2e3f19d` | test(m11): expand review and server integration coverage |
| `7de945e` | fix(m11): validate classroom handout against structured evidence |
| `79e00f0` | fix(m11): preserve bt709 color metadata without reencoding |
| `（本提交）` | docs(m11): correct m10 hash comparison and acceptance notes |

## 19. 尚待真人完成的任务

| 项 | 状态 | 操作 |
|---|---|---|
| 14 个口播术语（17 位置）+ 13 句整句音频的人工听检 | `AUDIO HUMAN REVIEW PENDING` | `python tools/audio_review_server.py` → http://127.0.0.1:8765/ → 分批“保存当前进度”→ 全部完成后“确认全部 13 句并完成听检” → `python tools/apply_audio_review.py`（dry-run）→ `--apply` → `python tools/update_release_status.py --apply` → `python tools/validate_all.py` |
| 真实教室投影/音响/后排可读性 | `CLASSROOM HARDWARE TEST PENDING` | 按 `docs/16-classroom-rehearsal-checklist.md` 现场完成，并填写 §4 记录表 |
| W1 原始语速（4.50 字/秒，六句 4.72–5.05 > 4.5 上限） | 保留 | 未重生成、未变速、未付费；如需彻底解决只能付费调速重生成或改写脚本重录 |

## 20. 当前真实发布状态

**COMPLETE WITH WARNINGS — AUDIO HUMAN REVIEW PENDING / CLASSROOM HARDWARE TEST PENDING**

- 工程项：全部完成（部分进度保存、完整提交、服务器安全、并发写、状态机两维度、issue 未 apply 即报、failed 证据严格校验、.gitignore 隐私、结构化证据校验、引用/讲义生成器、报告勘误、MP4 色彩标签无损修复、v1.0.2 发布包、质量指标与发布状态同步、课堂预检、62 项自动测试、validate_all 通过）。
- 人工项（只能真人完成）：14 个口播术语与 13 句音频的实际听检；真实教室投影与音响测试。
- 保留警告：W1 原始语速；W2 人工听检 pending；W7 真实教室测试 pending；技能 `asset-audit.mjs` Windows live 误报（静态 0 hit，由 asset-live-check 承担）。
